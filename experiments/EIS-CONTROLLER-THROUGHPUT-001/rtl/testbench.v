`timescale 1ns/1ps

module testbench;
  localparam integer FIFO_DEPTH = 16;
  localparam integer FIRMWARE_WORDS = 10;
  localparam [31:0] MMIO_BASE = 32'h1000_0000;
  localparam [31:0] REG_CONTROL = MMIO_BASE + 0;
  localparam [31:0] REG_LENGTH  = MMIO_BASE + 4;
  localparam [31:0] REG_STATUS  = MMIO_BASE + 8;
  localparam [31:0] REG_FW_DONE = MMIO_BASE + 12;
  localparam [31:0] DATA_XOR = 32'hA5C3_7E19;

  reg clk = 1'b0;
  reg resetn = 1'b0;
  always #5 clk = ~clk;

  wire trap;
  wire mem_valid, mem_instr;
  wire [31:0] mem_addr, mem_wdata, mem_rdata;
  wire [3:0] mem_wstrb;
  wire mem_ready = mem_valid;
  wire trace_valid;
  wire [35:0] trace_data;

  reg [31:0] firmware [0:255];
  reg [31:0] fifo [0:FIFO_DEPTH-1];

  reg stream_active = 0;
  reg stream_done = 0;
  reg firmware_done = 0;
  integer transfer_words = 0;
  integer producer_count = 0;
  integer consumed_count = 0;
  integer fifo_count = 0;
  integer wr_ptr = 0;
  integer rd_ptr = 0;
  integer fifo_high_watermark = 0;
  integer fifo_full_stall_cycles = 0;
  integer fifo_empty_stall_cycles = 0;
  integer integrity_errors = 0;
  integer mmio_transactions = 0;
  integer cycle_count = 0;
  integer retired_instructions = 0;
  integer stream_start_cycle = 0;
  integer stream_elapsed_cycles = 0;
  integer control_done_cycle = 0;
  integer firmware_init_index;

  wire push_word = stream_active &&
                   (producer_count < transfer_words) &&
                   (fifo_count < FIFO_DEPTH);
  wire pop_word = stream_active &&
                  (fifo_count > 0) &&
                  ((cycle_count % 5) != 0);

  assign mem_rdata =
      (mem_addr == REG_STATUS) ? {31'b0, stream_done} :
      (mem_addr >= MMIO_BASE && mem_addr < MMIO_BASE + 16) ? 32'b0 :
      (mem_addr < 1024) ? firmware[mem_addr[9:2]] : 32'b0;

  picorv32 #(
    .ENABLE_COUNTERS(1),
    .ENABLE_TRACE(1),
    .REGS_INIT_ZERO(1),
    .PROGADDR_RESET(32'h0000_0000)
  ) cpu (
    .clk(clk),
    .resetn(resetn),
    .trap(trap),
    .mem_valid(mem_valid),
    .mem_instr(mem_instr),
    .mem_ready(mem_ready),
    .mem_addr(mem_addr),
    .mem_wdata(mem_wdata),
    .mem_wstrb(mem_wstrb),
    .mem_rdata(mem_rdata),
    .irq(32'b0),
    .trace_valid(trace_valid),
    .trace_data(trace_data)
  );

  initial begin
    // Initialize the full modeled memory, then load only the ten committed
    // firmware words. The explicit read range avoids a misleading short-file
    // warning while keeping all out-of-image instruction reads deterministic.
    for (firmware_init_index = 0; firmware_init_index < 256; firmware_init_index = firmware_init_index + 1)
      firmware[firmware_init_index] = 32'b0;
    $readmemh("firmware.hex", firmware, 0, FIRMWARE_WORDS - 1);
    repeat (5) @(posedge clk);
    resetn <= 1'b1;
  end

  always @(posedge clk) begin
    if (!resetn) begin
      cycle_count <= 0;
    end else begin
      cycle_count <= cycle_count + 1;
      if (trace_valid)
        retired_instructions <= retired_instructions + 1;

      if (mem_valid && mem_ready && mem_wstrb != 0) begin
        if (mem_addr == REG_LENGTH) begin
          transfer_words <= mem_wdata;
          mmio_transactions <= mmio_transactions + 1;
        end else if (mem_addr == REG_CONTROL && mem_wdata[0]) begin
          stream_active <= 1'b1;
          stream_done <= 1'b0;
          producer_count <= 0;
          consumed_count <= 0;
          fifo_count <= 0;
          wr_ptr <= 0;
          rd_ptr <= 0;
          fifo_high_watermark <= 0;
          fifo_full_stall_cycles <= 0;
          fifo_empty_stall_cycles <= 0;
          integrity_errors <= 0;
          stream_start_cycle <= cycle_count;
          mmio_transactions <= mmio_transactions + 1;
        end else if (mem_addr == REG_FW_DONE && mem_wdata[0]) begin
          firmware_done <= 1'b1;
          control_done_cycle <= cycle_count;
          mmio_transactions <= mmio_transactions + 1;
        end else if (mem_addr < 1024) begin
          firmware[mem_addr[9:2]] <= mem_wdata;
        end
      end

      if (mem_valid && mem_ready && mem_wstrb == 0 &&
          mem_addr >= MMIO_BASE && mem_addr < MMIO_BASE + 16)
        mmio_transactions <= mmio_transactions + 1;

      if (stream_active) begin
        if (push_word) begin
          fifo[wr_ptr] <= producer_count ^ DATA_XOR;
          wr_ptr <= (wr_ptr + 1) % FIFO_DEPTH;
          producer_count <= producer_count + 1;
        end
        if (pop_word) begin
          if (fifo[rd_ptr] !== (consumed_count ^ DATA_XOR))
            integrity_errors <= integrity_errors + 1;
          rd_ptr <= (rd_ptr + 1) % FIFO_DEPTH;
          consumed_count <= consumed_count + 1;
          if (consumed_count + 1 >= transfer_words) begin
            stream_done <= 1'b1;
            stream_active <= 1'b0;
            stream_elapsed_cycles <= cycle_count - stream_start_cycle;
          end
        end
        case ({push_word, pop_word})
          2'b10: fifo_count <= fifo_count + 1;
          2'b01: fifo_count <= fifo_count - 1;
          default: fifo_count <= fifo_count;
        endcase
        if (stream_active && producer_count < transfer_words && fifo_count >= FIFO_DEPTH)
          fifo_full_stall_cycles <= fifo_full_stall_cycles + 1;
        if (stream_active && consumed_count < transfer_words && fifo_count == 0)
          fifo_empty_stall_cycles <= fifo_empty_stall_cycles + 1;
        if (fifo_count + ((push_word && !pop_word) ? 1 : 0) > fifo_high_watermark)
          fifo_high_watermark <= fifo_count + ((push_word && !pop_word) ? 1 : 0);
      end

      if (trap) begin
        $display("SIMULATION_FAIL: PicoRV32 trap asserted");
        $fatal(1);
      end

      if (firmware_done && stream_done) begin
        if (producer_count != transfer_words ||
            consumed_count != transfer_words ||
            fifo_count != 0 ||
            integrity_errors != 0) begin
          $display("SIMULATION_FAIL: stream integrity or count mismatch");
          $fatal(1);
        end
        $display("RESULT_JSON={\"cycles_to_control_done\":%0d,\"retired_instructions\":%0d,\"mmio_transactions\":%0d,\"stream_words\":%0d,\"stream_cycles\":%0d,\"stream_words_per_simulated_cycle\":%0.6f,\"fifo_depth_words\":%0d,\"fifo_high_watermark_words\":%0d,\"fifo_full_stall_cycles\":%0d,\"fifo_empty_stall_cycles\":%0d,\"integrity_errors\":%0d}",
          control_done_cycle,
          retired_instructions,
          mmio_transactions,
          consumed_count,
          stream_elapsed_cycles,
          consumed_count * 1.0 / stream_elapsed_cycles,
          FIFO_DEPTH,
          fifo_high_watermark,
          fifo_full_stall_cycles,
          fifo_empty_stall_cycles,
          integrity_errors);
        $finish;
      end

      if (cycle_count > 100000) begin
        $display("SIMULATION_FAIL: watchdog timeout");
        $fatal(1);
      end
    end
  end
endmodule
