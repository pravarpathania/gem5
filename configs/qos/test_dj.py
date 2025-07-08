import time

from gem5.coherence_protocol import CoherenceProtocol
from gem5.components.boards.x86_board import X86Board
from gem5.components.cachehierarchies.ruby.moesi_two_level_cache_hierarchy import (
    MOESITwoLevelCacheHierarchy,
)
from gem5.components.memory.multi_channel import DualChannelDDR4_2400
from gem5.components.processors.cpu_types import CPUTypes
from gem5.components.processors.simple_processor import SimpleProcessor
from gem5.isas import ISA
from gem5.resources.resource import (
    BinaryResource,
    DiskImageResource,
    obtain_resource,
)
from gem5.simulate.exit_event import ExitEvent
from gem5.simulate.simulator import Simulator
from gem5.utils.requires import requires

cache = MOESITwoLevelCacheHierarchy(
    l1d_size="32KiB",
    l1d_assoc=4,
    l1i_size="32KiB",
    l1i_assoc=4,
    l2_size="256KiB",
    l2_assoc=8,
    num_l2_banks=2,
)

# use to reduce the number of buffers available(32)
# from gem5.components.memory.multi_channel import DualChannelDDR3_1600
# memory = DualChannelDDR3_1600(size="3GiB")

memory = DualChannelDDR4_2400(size="3GiB")

processor = SimpleProcessor(
    cpu_type=CPUTypes.O3, isa=ISA.X86, num_cores=64
)

board = X86Board(
    clk_freq="3GHz", processor=processor, memory=memory, cache_hierarchy=cache
)

# -------------------------
# 4. Simple hello world binary instead of full OS
# -------------------------
# Use a simple hello world binary for testing the NoC
board.set_se_binary_workload(binary=obtain_resource("x86-hello64-static"))


# cjpeg_path = "/home/pravar/gem5/configs/qos/workloads/jpeg/jpeg-6a/cjpeg"
# cjpeg = BinaryResource(local_path=cjpeg_path)
# input_ppm = "/home/pravar/gem5/configs/qos/workloads/jpeg/input_small.ppm"

# # Use the correct arguments from runme_small.sh
# board.set_se_binary_workload(
#     binary=cjpeg,
#     arguments=["-dct", "int", "-progressive", "-opt", "-outfile", "output_small_encode.jpeg", input_ppm]
# )


# # For Dijkstra small
# dijkstra_path = "/home/pravar/gem5/configs/qos/workloads/dijkstra/dijkstra_small"
# dijkstra_binary = BinaryResource(local_path=dijkstra_path)
# input_file = "/home/pravar/gem5/configs/qos/workloads/dijkstra/input.dat"

# # From runme_small.sh: dijkstra_small input.dat > output_small.dat
# board.set_se_binary_workload(
#     binary=dijkstra_binary,
#     arguments=[input_file]
# )

# -------------------------
# 5. Run
# -------------------------
sim = Simulator(board=board)
print("Starting simulation with simplified config")
start = time.time()
sim.run()
print(f"Simulation finished in {time.time() - start:.2f}s")
