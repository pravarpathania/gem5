# import time
# from gem5.utils.requires import requires
# from gem5.coherence_protocol import CoherenceProtocol
# from gem5.isas import ISA
# from gem5.components.boards.x86_board import X86Board
# from gem5.components.memory.multi_channel import DualChannelDDR3_1600
# from gem5.components.cachehierarchies.ruby.moesi_two_level_cache_hierarchy import MOESITwoLevelCacheHierarchy
# from gem5.components.processors.simple_switchable_processor import SimpleSwitchableProcessor
# from gem5.components.processors.cpu_types import CPUTypes
# from gem5.resources.resource import DiskImageResource, obtain_resource
# from gem5.simulate.exit_event import ExitEvent
# from gem5.simulate.simulator import Simulator

# # -------------------------
# # 1. Requirements
# # -------------------------
# requires(
#     isa_required=ISA.X86,
#     coherence_protocol_required=CoherenceProtocol.MESI_TWO_LEVEL,
#     kvm_required=True
# )

# # -------------------------
# # 2. Cache + Memory Hierarchy
# # -------------------------
# NUM_CORES = 64
# NUM_L2_BANKS = 2

# # Safety check: ensure clean L2 mapping
# assert NUM_CORES % NUM_L2_BANKS == 0, "L2 banks must evenly divide number of cores"

# cache = MOESITwoLevelCacheHierarchy(
#     l1d_size="64KiB", l1d_assoc=8,
#     l1i_size="64KiB", l1i_assoc=8,
#     l2_size="512KiB", l2_assoc=16,
#     num_l2_banks=NUM_L2_BANKS,
# )

# memory = DualChannelDDR3_1600(size="3GiB")

# # -------------------------
# # 3. Processor + Board Setup
# # -------------------------
# processor = SimpleSwitchableProcessor(
#     starting_core_type=CPUTypes.KVM,
#     switch_core_type=CPUTypes.TIMING,
#     isa=ISA.X86,
#     num_cores=NUM_CORES
# )

# board = X86Board(
#     clk_freq="3GHz",
#     processor=processor,
#     memory=memory,
#     cache_hierarchy=cache
# )

# # -------------------------
# # 4. Kernel + Disk + Readfile Setup
# # -------------------------
# kernel = obtain_resource("x86-linux-kernel-6.8.0-52-generic")
# disk = DiskImageResource("/home/pravar/.cache/gem5/x86-ubuntu-24.04-20241219")

# # readfile_script = "echo Hello from gem5; sleep 1; m5 exit"

# readfile_script="m5 exit;" \
#         + "echo 'This is running on Timing CPU cores.';" \
#         + "sleep 1;" \
#         + "m5 exit;"

# board.set_kernel_disk_workload(
#     kernel=kernel,
#     disk_image=disk,
#     readfile_contents=readfile_script,
#     kernel_args=[
#         "earlyprintk=ttyS0",
#         "console=ttyS0",
#         "root=/dev/sda",              # required to mount root
#         "maxcpus=64"                  # prevent SMP stalls
#     ]
# )

# # -------------------------
# # 5. Exit Handler (Delay Switch)
# # -------------------------
# def exit_handler():
#     print("Exit #1: Kernel boot completed")
#     yield False  # Let init and services start

#     print("Exit #2: Switching CPU type KVM → TIMING")
#     processor.switch()
#     yield False  # Continue simulation in detailed mode

#     print("Exit #3: Final exit")
#     yield True

# # -------------------------
# # 6. Launch
# # -------------------------
# sim = Simulator(board=board, on_exit_event={ExitEvent.EXIT: exit_handler()})
# print("Starting full-system simulation")
# start = time.time()
# sim.run()
# print(f"Simulation finished in {time.time() - start:.2f}s")
import time

from gem5.coherence_protocol import CoherenceProtocol
from gem5.components.boards.x86_board import X86Board
from gem5.components.cachehierarchies.ruby.moesi_two_level_cache_hierarchy import (
    MOESITwoLevelCacheHierarchy,
)
from gem5.components.memory.multi_channel import DualChannelDDR3_1600
from gem5.components.processors.cpu_types import CPUTypes
from gem5.components.processors.simple_switchable_processor import (
    SimpleSwitchableProcessor,
)
from gem5.isas import ISA
from gem5.resources.resource import (
    DiskImageResource,
    obtain_resource,
)
from gem5.simulate.exit_event import ExitEvent
from gem5.simulate.simulator import Simulator
from gem5.utils.requires import requires

# -------------------------
# 1. Requirements
# -------------------------
requires(
    isa_required=ISA.X86,
    coherence_protocol_required=CoherenceProtocol.MESI_TWO_LEVEL,
    kvm_required=True,
)

# -------------------------
# 2. Cache + Memory Hierarchy
# -------------------------
NUM_CORES = 64
NUM_L2_BANKS = 2

# Safety check: ensure clean L2 mapping
assert (
    NUM_CORES % NUM_L2_BANKS == 0
), "L2 banks must evenly divide number of cores"

cache = MOESITwoLevelCacheHierarchy(
    l1d_size="64KiB",
    l1d_assoc=8,
    l1i_size="64KiB",
    l1i_assoc=8,
    l2_size="512KiB",
    l2_assoc=16,
    num_l2_banks=NUM_L2_BANKS,
)

memory = DualChannelDDR3_1600(size="3GiB")

# -------------------------
# 3. Processor + Board Setup
# -------------------------
processor = SimpleSwitchableProcessor(
    starting_core_type=CPUTypes.KVM,
    switch_core_type=CPUTypes.TIMING,
    isa=ISA.X86,
    num_cores=NUM_CORES,
)

board = X86Board(
    clk_freq="3GHz", processor=processor, memory=memory, cache_hierarchy=cache
)

# -------------------------
# 4. Kernel + Disk + Readfile Setup
# -------------------------
kernel = obtain_resource("x86-linux-kernel-6.8.0-52-generic")
disk = DiskImageResource("/home/pravar/.cache/gem5/x86-ubuntu-24.04-20241219")

# Simple readfile for testing
readfile_script = "echo 'Hello from gem5!'; m5 exit"

# CRITICAL: Add these kernel parameters to fix SMP boot issues
board.set_kernel_disk_workload(
    kernel=kernel,
    disk_image=disk,
    readfile_contents=readfile_script,
    kernel_args=[
        "earlyprintk=ttyS0",
        "console=ttyS0",
        "root=/dev/sda",
        "maxcpus=64",
        # IMPORTANT: Add these for SMP stability
        "nosmp",  # Disable SMP initially for testing
        "noapic",  # Disable APIC complications
        "nokaslr",  # Disable KASLR
        "init=/bin/bash",  # Skip systemd, go straight to bash
        "rw",  # Mount root as read-write
        "panic=1",  # Reboot on panic after 1 second
        "no_timer_check",  # Disable timer checks
    ],
)


# -------------------------
# 5. Simple Exit Handler
# -------------------------
def exit_handler():
    print("Exit event: Simulation complete")
    yield True  # End simulation immediately


# -------------------------
# 6. Launch
# -------------------------
sim = Simulator(board=board, on_exit_event={ExitEvent.EXIT: exit_handler()})
print("Starting full-system simulation")
start = time.time()
sim.run()
print(f"Simulation finished in {time.time() - start:.2f}s")
