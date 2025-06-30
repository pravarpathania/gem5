
# 1. PERIODIC MANUAL INJECTION
# Inject 1 packet every 100 cycles starting at cycle 100, for 10 injection events
# ./build/NULL/gem5.debug configs/qos/garnet_synth.py \                                         
#     --num-cpus=16 \                                                                 
#     --num-dirs=16 \
#     --network=garnet \
#     --topology=Mesh_XY \
#     --mesh-rows=4 \
#     --sim-cycles=2000 \
#     --synthetic=uniform_random \
#     --manual-injection \
#     --injection-mode=periodic \
#     --injection-start=100 \
#     --injection-period=100 \
#     --injection-count=10 \
#     --packets-per-injection=1

# 2. BURST INJECTION
# Create bursts of 5 packets at cycles 100, 500, and 1000
# ./build/NULL/gem5.debug configs/qos/garnet_synth.py \
#     --num-cpus=16 \
#     --num-dirs=16 \
#     --network=garnet \
#     --topology=Mesh_XY \
#     --mesh-rows=4 \
#     --sim-cycles=1500 \
#     --synthetic=tornado \
#     --manual-injection \
#     --injection-mode=burst \
#     --burst-starts="100,500,1000" \
#     --burst-length=5 \
#     --burst-period=1 \
#     --packets-per-injection=1

# 3. CUSTOM INJECTION SCHEDULE
# Inject at specific cycles: 50, 150, 300, 600, 800
# ./build/NULL/gem5.debug --debug-flags=GarnetSyntheticTraffic configs/qos/garnet_synth.py \
#     --num-cpus=16 \
#     --num-dirs=16 \
#     --network=garnet \
#     --topology=Mesh_XY \
#     --mesh-rows=4 \
#     --sim-cycles=10000 \
#     --synthetic=transpose \
#     --manual-injection \
#     --injection-mode=custom \
#     --custom-schedule="50,150,300,600,800" \
#     --packets-per-injection=2

# 4. FILE-BASED INJECTION
# Load injection schedule from a file
# ./build/NULL/gem5.debug configs/qos/garnet_synth.py \
#     --num-cpus=16 \
#     --num-dirs=16 \
#     --network=garnet \
#     --topology=Mesh_XY \
#     --mesh-rows=4 \
#     --sim-cycles=2000 \
#     --synthetic=neighbor \
#     --manual-injection \
#     --injection-mode=file \
#     --injection-file="my_injection_schedule.txt" \
#     --packets-per-injection=1

import argparse
import os
import sys
import m5
from m5.defines import buildEnv
from m5.objects import *
from m5.util import addToPath

addToPath("../")
from common import Options
from ruby import Ruby

# Get paths we might need.  It's expected this file is in m5/configs/example.
config_path = os.path.dirname(os.path.abspath(__file__))
config_root = os.path.dirname(config_path)
m5_root = os.path.dirname(config_root)

# Helper functions for creating injection schedules
def create_periodic_injection_schedule(start_cycle, period, num_injections):
    """
    Creates a periodic injection schedule.
    
    Args:
        start_cycle: First cycle to inject packets
        period: Number of cycles between injections
        num_injections: Total number of injection events
    
    Returns:
        List of cycle numbers for injection_times parameter
    """
    return [start_cycle + i * period for i in range(num_injections)]

def create_burst_injection_schedule(burst_starts, burst_length, burst_period):
    """
    Creates a burst injection schedule with multiple packets in quick succession.
    
    Args:
        burst_starts: List of cycles when bursts should start
        burst_length: Number of consecutive cycles to inject in each burst
        burst_period: Cycles between injections within a burst (usually 1)
    
    Returns:
        List of cycle numbers for injection_times parameter
    """
    injection_times = []
    for burst_start in burst_starts:
        for i in range(burst_length):
            injection_times.append(burst_start + i * burst_period)
    return sorted(injection_times)

def create_custom_injection_schedule(*cycle_lists):
    """
    Creates a custom injection schedule by combining multiple lists.
    
    Args:
        *cycle_lists: Variable number of lists containing cycle numbers
    
    Returns:
        Sorted list of all cycle numbers for injection_times parameter
    """
    all_times = []
    for cycle_list in cycle_lists:
        all_times.extend(cycle_list)
    return sorted(list(set(all_times)))  # Remove duplicates and sort

def load_injection_schedule_from_file(filename):
    """
    Loads injection schedule from a text file.
    
    Args:
        filename: Path to file containing one cycle number per line
    
    Returns:
        List of cycle numbers for injection_times parameter
    """
    injection_times = []
    try:
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):  # Skip empty lines and comments
                    injection_times.append(int(line))
    except FileNotFoundError:
        print(f"Warning: Injection schedule file '{filename}' not found")
    except ValueError as e:
        print(f"Error parsing injection schedule file: {e}")
    
    return sorted(injection_times)

def create_hotspot_schedule(total_cpus, hotspot_ids, normal_start, normal_period, 
                          normal_count, hotspot_start, hotspot_period, hotspot_count):
    """
    Create different injection schedules for hotspot and normal nodes.
    
    Args:
        total_cpus: Total number of CPUs
        hotspot_ids: List of CPU IDs that should be hotspots
        normal_start, normal_period, normal_count: Schedule for normal nodes
        hotspot_start, hotspot_period, hotspot_count: Schedule for hotspot nodes
    
    Returns:
        List of injection schedules, one per CPU
    """
    schedules = []
    for cpu_id in range(total_cpus):
        if cpu_id in hotspot_ids:
            schedule = create_periodic_injection_schedule(
                hotspot_start, hotspot_period, hotspot_count
            )
        else:
            schedule = create_periodic_injection_schedule(
                normal_start, normal_period, normal_count
            )
        schedules.append(schedule)
    return schedules

# Argument parser setup
parser = argparse.ArgumentParser()
Options.addNoISAOptions(parser)

# Traffic pattern options
parser.add_argument(
    "--synthetic",
    default="uniform_random",
    choices=[
        "uniform_random",
        "tornado",
        "bit_complement",
        "bit_reverse",
        "bit_rotation",
        "neighbor",
        "shuffle",
        "transpose",
    ],
)

# Basic injection parameters
parser.add_argument(
    "-i",
    "--injectionrate",
    type=float,
    default=0.1,
    metavar="I",
    help="Injection rate in packets per cycle per node. \
                        Takes decimal value between 0 to 1 (eg. 0.225). \
                        Number of digits after 0 depends upon --precision.",
)

parser.add_argument(
    "--precision",
    type=int,
    default=3,
    help="Number of digits of precision after decimal point\
                        for injection rate",
)

parser.add_argument(
    "--sim-cycles", type=int, default=1000, help="Number of simulation cycles"
)

parser.add_argument(
    "--num-packets-max",
    type=int,
    default=-1,
    help="Stop injecting after --num-packets-max.\
                        Set to -1 to disable.",
)

parser.add_argument(
    "--single-sender-id",
    type=int,
    default=-1,
    help="Only inject from this sender.\
                        Set to -1 to disable.",
)

parser.add_argument(
    "--single-dest-id",
    type=int,
    default=-1,
    help="Only send to this destination.\
                        Set to -1 to disable.",
)

parser.add_argument(
    "--inj-vnet",
    type=int,
    default=-1,
    choices=[-1, 0, 1, 2],
    help="Only inject in this vnet (0, 1 or 2).\
                        0 and 1 are 1-flit, 2 is 5-flit.\
                        Set to -1 to inject randomly in all vnets.",
)

# Manual injection parameters
parser.add_argument(
    "--manual-injection",
    action="store_true",
    default=False,
    help="Enable manual injection mode. When enabled, packets are injected \
                        only at specific cycle numbers instead of probabilistically.",
)

parser.add_argument(
    "--injection-mode",
    default="periodic",
    choices=["periodic", "burst", "hotspot", "custom", "file"],
    help="Manual injection mode: \
                        periodic=regular intervals, \
                        burst=concentrated injections, \
                        hotspot=some nodes inject more, \
                        custom=user-defined pattern, \
                        file=load from file",
)

# Periodic injection parameters
parser.add_argument(
    "--injection-start",
    type=int,
    default=100,
    help="Starting cycle for injection (periodic mode). Default: 100",
)

parser.add_argument(
    "--injection-period",
    type=int,
    default=100,
    help="Cycles between injections (periodic mode). Default: 100",
)

parser.add_argument(
    "--injection-count",
    type=int,
    default=10,
    help="Number of injection events (periodic mode). Default: 10",
)

# Burst injection parameters
parser.add_argument(
    "--burst-starts",
    type=str,
    default="100,500,1000",
    help="Comma-separated list of burst start cycles. Default: 100,500,1000",
)

parser.add_argument(
    "--burst-length",
    type=int,
    default=5,
    help="Number of consecutive injections per burst. Default: 5",
)

parser.add_argument(
    "--burst-period",
    type=int,
    default=1,
    help="Cycles between injections within a burst. Default: 1",
)

# Hotspot parameters
parser.add_argument(
    "--hotspot-nodes",
    type=str,
    default="0,5,10,15",
    help="Comma-separated list of hotspot node IDs. Default: 0,5,10,15",
)

parser.add_argument(
    "--hotspot-period",
    type=int,
    default=25,
    help="Injection period for hotspot nodes. Default: 25",
)

parser.add_argument(
    "--normal-period",
    type=int,
    default=100,
    help="Injection period for normal nodes. Default: 100",
)

# File-based injection
parser.add_argument(
    "--injection-file",
    type=str,
    default="injection_schedule.txt",
    help="File containing injection schedule (one cycle per line). Default: injection_schedule.txt",
)

# Custom injection
parser.add_argument(
    "--custom-schedule",
    type=str,
    default="100,200,300,400,500",
    help="Comma-separated list of injection cycles for custom mode. Default: 100,200,300,400,500",
)

# Per-injection packet count
parser.add_argument(
    "--packets-per-injection",
    type=int,
    default=1,
    help="Number of packets to inject at each injection time. Default: 1",
)

# Per-node custom schedules
parser.add_argument(
    "--per-node-schedules",
    action="store_true",
    default=False,
    help="Create different injection schedules for each node",
)

#
# Add the ruby specific and protocol specific options
#
Ruby.define_options(parser)

args = parser.parse_args()

# Validate arguments
if args.manual_injection and args.injection_mode == "file":
    if not os.path.exists(args.injection_file):
        print(f"Warning: Injection file {args.injection_file} does not exist")
        print("Creating example injection file...")
        with open(args.injection_file, 'w') as f:
            f.write("# Example injection schedule\n")
            f.write("# One cycle number per line\n")
            for cycle in range(100, 1000, 100):
                f.write(f"{cycle}\n")

# Create injection schedules based on mode
def create_injection_schedules():
    """Create injection schedules based on command line arguments"""
    
    if not args.manual_injection:
        return [[] for _ in range(args.num_cpus)]  # Empty schedules for probabilistic mode
    
    if args.injection_mode == "periodic":
        if args.per_node_schedules:
            # Different periodic schedules for each node
            schedules = []
            for i in range(args.num_cpus):
                start = args.injection_start + i * 10  # Offset start times
                schedule = create_periodic_injection_schedule(
                    start, args.injection_period, args.injection_count
                )
                schedules.append(schedule)
            return schedules
        else:
            # Same periodic schedule for all nodes
            schedule = create_periodic_injection_schedule(
                args.injection_start, args.injection_period, args.injection_count
            )
            return [schedule for _ in range(args.num_cpus)]
    
    elif args.injection_mode == "burst":
        burst_starts = [int(x.strip()) for x in args.burst_starts.split(',')]
        schedule = create_burst_injection_schedule(
            burst_starts, args.burst_length, args.burst_period
        )
        return [schedule for _ in range(args.num_cpus)]
    
    elif args.injection_mode == "hotspot":
        hotspot_ids = [int(x.strip()) for x in args.hotspot_nodes.split(',')]
        schedules = create_hotspot_schedule(
            args.num_cpus, hotspot_ids,
            args.injection_start, args.normal_period, args.injection_count,
            args.injection_start, args.hotspot_period, args.injection_count * 4
        )
        return schedules
    
    elif args.injection_mode == "custom":
        custom_cycles = [int(x.strip()) for x in args.custom_schedule.split(',')]
        return [custom_cycles for _ in range(args.num_cpus)]
    
    elif args.injection_mode == "file":
        schedule = load_injection_schedule_from_file(args.injection_file)
        return [schedule for _ in range(args.num_cpus)]
    
    else:
        print(f"Unknown injection mode: {args.injection_mode}")
        return [[] for _ in range(args.num_cpus)]

# Create injection schedules
injection_schedules = create_injection_schedules()

# Create CPU traffic generators with enhanced parameters
cpus = []
for i in range(args.num_cpus):
    cpu = GarnetSyntheticTraffic(
        num_packets_max=args.num_packets_max,
        single_sender=args.single_sender_id,
        single_dest=args.single_dest_id,
        sim_cycles=args.sim_cycles,
        traffic_type=args.synthetic,
        inj_rate=args.injectionrate,
        inj_vnet=args.inj_vnet,
        precision=args.precision,
        num_dest=args.num_dirs,
        # Manual injection parameters
        manual_injection=args.manual_injection,
        injection_times=injection_schedules[i],
        packets_per_injection=args.packets_per_injection,
    )
    cpus.append(cpu)

# Print configuration information
print("=== Traffic Generator Configuration ===")
print(f"Number of CPUs: {args.num_cpus}")
print(f"Number of directories: {args.num_dirs}")
print(f"Traffic type: {args.synthetic}")
print(f"Simulation cycles: {args.sim_cycles}")

if args.manual_injection:
    print(f"Manual injection mode: {args.injection_mode}")
    print(f"Packets per injection: {args.packets_per_injection}")
    
    if args.injection_mode == "periodic":
        print(f"Periodic injection: start={args.injection_start}, period={args.injection_period}, count={args.injection_count}")
        if args.per_node_schedules:
            print("Per-node schedules: Different timing for each node")
    elif args.injection_mode == "burst":
        print(f"Burst injection: starts={args.burst_starts}, length={args.burst_length}, period={args.burst_period}")
    elif args.injection_mode == "hotspot":
        print(f"Hotspot injection: nodes={args.hotspot_nodes}, hotspot_period={args.hotspot_period}, normal_period={args.normal_period}")
    elif args.injection_mode == "custom":
        print(f"Custom injection: cycles={args.custom_schedule}")
    elif args.injection_mode == "file":
        print(f"File-based injection: {args.injection_file}")
    
    # Show schedule for first few CPUs
    for i in range(min(4, args.num_cpus)):
        if injection_schedules[i]:
            schedule_preview = injection_schedules[i][:10]  # First 10 injection times
            more_indicator = "..." if len(injection_schedules[i]) > 10 else ""
            print(f"CPU {i} schedule: {schedule_preview}{more_indicator}")
        else:
            print(f"CPU {i} schedule: Empty")
            
else:
    print(f"Probabilistic injection rate: {args.injectionrate}")
    print(f"Precision: {args.precision}")

print("========================================")

# create the desired simulated system
system = System(cpu=cpus, mem_ranges=[AddrRange(args.mem_size)])

# Create a top-level voltage domain and clock domain
system.voltage_domain = VoltageDomain(voltage=args.sys_voltage)
system.clk_domain = SrcClockDomain(
    clock=args.sys_clock, voltage_domain=system.voltage_domain
)

Ruby.create_system(args, False, system)

# Create a seperate clock domain for Ruby
system.ruby.clk_domain = SrcClockDomain(
    clock=args.ruby_clock, voltage_domain=system.voltage_domain
)

i = 0
for ruby_port in system.ruby._cpu_ports:
    #
    # Tie the cpu test ports to the ruby cpu port
    #
    cpus[i].test = ruby_port.in_ports
    i += 1

# -----------------------
# run simulation
# -----------------------
root = Root(full_system=False, system=system)
root.system.mem_mode = "timing"

# Not much point in this being higher than the L1 latency
m5.ticks.setGlobalFrequency("1ps")

# instantiate configuration
m5.instantiate()

print("\n=== Starting Simulation ===")
if args.manual_injection:
    total_scheduled_injections = sum(len(schedule) for schedule in injection_schedules)
    print(f"Total scheduled injections across all CPUs: {total_scheduled_injections}")

# simulate until program terminates
exit_event = m5.simulate(args.abs_max_tick)

print("Exiting @ tick", m5.curTick(), "because", exit_event.getCause())

# Print final statistics
print("\n=== Final Statistics ===")
if args.manual_injection:
    print(f"Manual injection mode: {args.injection_mode}")
    for i in range(min(args.num_cpus, 8)):  # Show stats for first 8 CPUs
        scheduled_count = len(injection_schedules[i])
        total_packets = scheduled_count * args.packets_per_injection
        print(f"CPU {i}: {scheduled_count} injection events, {total_packets} total packets scheduled")
else:
    print(f"Probabilistic injection with rate {args.injectionrate}")

print("========================")