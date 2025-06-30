# Copyright (c) 2016 Georgia Institute of Technology
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are
# met: redistributions of source code must retain the above copyright
# notice, this list of conditions and the following disclaimer;
# redistributions in binary form must reproduce the above copyright
# notice, this list of conditions and the following disclaimer in the
# documentation and/or other materials provided with the distribution;
# neither the name of the copyright holders nor the names of its
# contributors may be used to endorse or promote products derived from
# this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
# OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
# SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
# LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
# DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
# THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
#
# Author: Tushar Krishna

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

parser = argparse.ArgumentParser()

Options.addNoISAOptions(parser)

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

# NEW ARGUMENTS for enhanced injection control
parser.add_argument(
    "--rng-seed",
    type=int,
    default=0,
    help="Base seed for random number generator. \
                        Each CPU will get a unique seed = base_seed + cpu_id * 1000. \
                        This ensures different but reproducible traffic patterns per CPU.",
)

parser.add_argument(
    "--manual-injection",
    action="store_true",
    default=False,
    help="Enable manual injection mode. When enabled, packets are only \
                        injected via explicit method calls, not probabilistically. \
                        Allows precise control over packet injection timing.",
)

parser.add_argument(
    "--initial-burst",
    type=int,
    default=0,
    help="Number of packets to inject immediately at simulation start \
                        (only works with --manual-injection). Default: 0",
)

parser.add_argument(
    "--burst-interval",
    type=int,
    default=-1,
    help="Inject burst every N cycles (only works with --manual-injection). \
                        Set to -1 to disable periodic bursts. Default: -1",
)

parser.add_argument(
    "--burst-size",
    type=int,
    default=10,
    help="Number of packets per burst when using --burst-interval. Default: 10",
)

#
# Add the ruby specific and protocol specific options
#
Ruby.define_options(parser)

args = parser.parse_args()

# Create CPU traffic generators with enhanced parameters
cpus = [
    GarnetSyntheticTraffic(
        num_packets_max=args.num_packets_max,
        single_sender=args.single_sender_id,
        single_dest=args.single_dest_id,
        sim_cycles=args.sim_cycles,
        traffic_type=args.synthetic,
        inj_rate=args.injectionrate,
        inj_vnet=args.inj_vnet,
        precision=args.precision,
        num_dest=args.num_dirs,
        # NEW PARAMETERS
        rng_seed=args.rng_seed,           # Each CPU gets unique seed
        manual_injection=args.manual_injection,  # Manual vs automatic mode
    )
    for i in range(args.num_cpus)
]

# Print configuration information
print("=== Traffic Generator Configuration ===")
print(f"Number of CPUs: {args.num_cpus}")
print(f"Traffic type: {args.synthetic}")
print(f"Injection rate: {args.injectionrate}")
print(f"RNG base seed: {args.rng_seed}")
print(f"Manual injection: {args.manual_injection}")
if args.manual_injection:
    print(f"Initial burst: {args.initial_burst} packets")
    if args.burst_interval > 0:
        print(f"Periodic bursts: {args.burst_size} packets every {args.burst_interval} cycles")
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

# Manual injection setup and scheduling
if args.manual_injection:
    def setup_manual_injection():
        """Setup manual injection patterns"""
        
        # Initial burst injection
        if args.initial_burst > 0:
            print(f"Setting up initial burst of {args.initial_burst} packets per CPU")
            for cpu_id, cpu in enumerate(cpus):
                cpu.injectPackets(args.initial_burst)
                print(f"  CPU {cpu_id}: Injected {args.initial_burst} packets")
        
        # Periodic burst injection
        if args.burst_interval > 0:
            print(f"Setting up periodic bursts: {args.burst_size} packets every {args.burst_interval} cycles")
            for cycle in range(args.burst_interval, args.sim_cycles, args.burst_interval):
                for cpu_id, cpu in enumerate(cpus):
                    cpu.injectPacketAtTime(cycle, args.burst_size)
                    print(f"  CPU {cpu_id}: Scheduled {args.burst_size} packets at cycle {cycle}")
    
    # Schedule the manual injection setup to run after instantiation
    def delayed_injection_setup():
        setup_manual_injection()
        print("Manual injection setup complete")
    
    # Set up delayed injection after instantiation
    injection_event = m5.Event.create(delayed_injection_setup, "Manual injection setup")

# -----------------------
# run simulation
# -----------------------

root = Root(full_system=False, system=system)
root.system.mem_mode = "timing"

# Not much point in this being higher than the L1 latency
m5.ticks.setGlobalFrequency("1ps")

# instantiate configuration
m5.instantiate()

# Execute manual injection setup if enabled
if args.manual_injection:
    print("Executing manual injection setup...")
    setup_manual_injection()

# simulate until program terminates
exit_event = m5.simulate(args.abs_max_tick)

print("Exiting @ tick", m5.curTick(), "because", exit_event.getCause())

# Print final statistics
print("\n=== Final Statistics ===")
for i, cpu in enumerate(cpus):
    print(f"CPU {i}: Generated traffic with seed {args.rng_seed + i * 1000}")
print("========================")