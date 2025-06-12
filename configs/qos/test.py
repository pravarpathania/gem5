# from gem5.components.boards.simple_board import SimpleBoard
# from gem5.components.cachehierarchies.ruby.mesi_two_level_cache_hierarchy import MESITwoLevelCacheHierarchy
# from gem5.components.memory import DualChannelDDR4_2400
# from gem5.components.processors.simple_processor import SimpleProcessor
# from gem5.components.processors.cpu_types import CPUTypes
# from gem5.isas import ISA
# from gem5.resources.resource import Resource
# from gem5.simulate.simulator import Simulator

# # Cache + memory setup
# cache_hierarchy = MESITwoLevelCacheHierarchy(
#     l1d_size="32kB", l1d_assoc=8,
#     l1i_size="32kB", l1i_assoc=8,
#     l2_size="256kB", l2_assoc=16,
#     num_l2_banks=2
# )
# memory = DualChannelDDR4_2400("3GiB")

# # Processor with unique core_ids
# processor = SimpleProcessor(
#     cpu_type=CPUTypes.TIMING,
#     num_cores=2,
#     isa=ISA.X86
# )

# board = SimpleBoard(
#     clk_freq="2GHz",
#     processor=processor,
#     memory=memory,
#     cache_hierarchy=cache_hierarchy
# )

# binary = Resource("x86-hello64-static")
# board.set_se_binary_workload(binary)

# simulator = Simulator(board=board)
# print("Starting simulation...")
# simulator.run()
# print("Simulation complete.")


import os

import m5
from m5.objects import *

from gem5.components.boards.simple_board import SimpleBoard
from gem5.components.cachehierarchies.ruby.mesi_two_level_cache_hierarchy import (
    MESITwoLevelCacheHierarchy,
)
from gem5.components.memory import DualChannelDDR4_2400
from gem5.components.processors.cpu_types import CPUTypes
from gem5.components.processors.simple_processor import SimpleProcessor
from gem5.isas import ISA
from gem5.resources.resource import obtain_resource
from gem5.simulate.simulator import Simulator

# Load binary via obtain_resource
binary = obtain_resource("x86-hello64-static", resource_version="1.0.0")

# Configure system
cache_h = MESITwoLevelCacheHierarchy(
    l1d_size="32KiB",
    l1d_assoc=8,
    l1i_size="32KiB",
    l1i_assoc=8,
    l2_size="256KiB",
    l2_assoc=16,
    num_l2_banks=2,
)
memory = DualChannelDDR4_2400(size="2GiB")

processor = SimpleProcessor(cpu_type=CPUTypes.TIMING, num_cores=1, isa=ISA.X86)

board = SimpleBoard(
    clk_freq="2GHz",
    processor=processor,
    memory=memory,
    cache_hierarchy=cache_h,
)
board.set_se_binary_workload(binary)

# Run simulation
sim = Simulator(board=board)
print("Starting SE-mode MESI hello simulation...")
sim.run()
print("Done at tick", m5.curTick())
