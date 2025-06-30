# # Copyright (c) 2016 Georgia Institute of Technology
# # All rights reserved.
# #
# # Redistribution and use in source and binary forms, with or without
# # modification, are permitted provided that the following conditions are
# # met: redistributions of source code must retain the above copyright
# # notice, this list of conditions and the following disclaimer;
# # redistributions in binary form must reproduce the above copyright
# # notice, this list of conditions and the following disclaimer in the
# # documentation and/or other materials provided with the distribution;
# # neither the name of the copyright holders nor the names of its
# # contributors may be used to endorse or promote products derived from
# # this software without specific prior written permission.
# #
# # THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# # "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# # LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# # A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
# # OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
# # SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
# # LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
# # DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
# # THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# # (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# # OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

# from m5.objects.ClockedObject import ClockedObject
# from m5.params import *
# from m5.proxy import *


# class GarnetSyntheticTraffic(ClockedObject):
#     type = "GarnetSyntheticTraffic"
#     cxx_header = (
#         "cpu/testers/garnet_synthetic_traffic/GarnetSyntheticTraffic.hh"
#     )
#     cxx_class = "gem5::GarnetSyntheticTraffic"

#     block_offset = Param.Int(6, "block offset in bits")
#     num_dest = Param.Int(1, "Number of Destinations")
#     memory_size = Param.Int(65536, "memory size")
#     sim_cycles = Param.Int(1000, "Number of simulation cycles")
#     num_packets_max = Param.Int(
#         -1,
#         "Max number of packets to send. \
#                         Default is to keep sending till simulation ends",
#     )
#     single_sender = Param.Int(
#         -1,
#         "Send only from this node. \
#                                    By default every node sends",
#     )
#     single_dest = Param.Int(
#         -1,
#         "Send only to this dest. \
#                                  Default depends on traffic_type",
#     )
#     traffic_type = Param.String("uniform_random", "Traffic type")
#     inj_rate = Param.Float(0.1, "Packet injection rate")
#     inj_vnet = Param.Int(
#         -1,
#         "Vnet to inject in. \
#                               0 and 1 are 1-flit, 2 is 5-flit. \
#                                 Default is to inject in all three vnets",
#     )
#     precision = Param.Int(
#         3,
#         "Number of digits of precision \
#                               after decimal point",
#     )
#     response_limit = Param.Cycles(
#         5000000,
#         "Cycles before exiting \
#                                             due to lack of progress",
#     )
#     test = RequestPort("Port to the memory system to test")
#     system = Param.System(Parent.any, "System we belong to")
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

from m5.objects.ClockedObject import ClockedObject
from m5.params import *
from m5.proxy import *


class GarnetSyntheticTraffic(ClockedObject):
    type = "GarnetSyntheticTraffic"
    cxx_header = (
        "cpu/testers/garnet_synthetic_traffic/GarnetSyntheticTraffic.hh"
    )
    cxx_class = "gem5::GarnetSyntheticTraffic"

    block_offset = Param.Int(6, "block offset in bits")
    num_dest = Param.Int(1, "Number of Destinations")
    memory_size = Param.Int(65536, "memory size")
    sim_cycles = Param.Int(1000, "Number of simulation cycles")
    num_packets_max = Param.Int(
        -1,
        "Max number of packets to send. \
                        Default is to keep sending till simulation ends",
    )
    single_sender = Param.Int(
        -1,
        "Send only from this node. \
                                   By default every node sends",
    )
    single_dest = Param.Int(
        -1,
        "Send only to this dest. \
                                 Default depends on traffic_type",
    )
    traffic_type = Param.String("uniform_random", "Traffic type")
    inj_rate = Param.Float(0.1, "Packet injection rate")
    inj_vnet = Param.Int(
        -1,
        "Vnet to inject in. \
                              0 and 1 are 1-flit, 2 is 5-flit. \
                                Default is to inject in all three vnets",
    )
    precision = Param.Int(
        3,
        "Number of digits of precision \
                              after decimal point",
    )
    response_limit = Param.Cycles(
        5000000,
        "Cycles before exiting \
                                            due to lack of progress",
    )
    
    # Manual injection control parameters
    manual_injection = Param.Bool(
        False,
        "Enable manual injection mode. When True, \
                                    packets are injected only at specified times \
                                    instead of using probabilistic injection"
    )
    injection_times = VectorParam.Tick(
        [],
        "List of cycle numbers when packets should be injected. \
                                      Only used when manual_injection is True. \
                                      Example: [100, 200, 300, 500] will inject \
                                      packets at cycles 100, 200, 300, and 500"
    )
    packets_per_injection = Param.Int(
        1,
        "Number of packets to inject at each injection time. \
                                        Only used when manual_injection is True"
    )
    
    test = RequestPort("Port to the memory system to test")
    system = Param.System(Parent.any, "System we belong to")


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
    
    Example:
        # Inject every 50 cycles starting at cycle 100, for 10 injections
        times = create_periodic_injection_schedule(100, 50, 10)
        # Result: [100, 150, 200, 250, 300, 350, 400, 450, 500, 550]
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
    
    Example:
        # Create bursts of 5 packets each, starting at cycles 100 and 500
        times = create_burst_injection_schedule([100, 500], 5, 1)
        # Result: [100, 101, 102, 103, 104, 500, 501, 502, 503, 504]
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
    
    Example:
        # Combine periodic and custom injections
        periodic = create_periodic_injection_schedule(100, 50, 5)
        custom = [25, 75, 325, 375]
        times = create_custom_injection_schedule(periodic, custom)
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
    
    File format example:
        100
        200
        300
        500
        750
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


# Example usage in a gem5 configuration script:
"""
# Example 1: Periodic injection every 100 cycles
tester = GarnetSyntheticTraffic()
tester.manual_injection = True
tester.injection_times = create_periodic_injection_schedule(100, 100, 10)
tester.packets_per_injection = 1

# Example 2: Burst injections
tester = GarnetSyntheticTraffic()
tester.manual_injection = True
tester.injection_times = create_burst_injection_schedule([100, 500, 1000], 5, 1)
tester.packets_per_injection = 1

# Example 3: Custom schedule from file
tester = GarnetSyntheticTraffic()
tester.manual_injection = True
tester.injection_times = load_injection_schedule_from_file("injection_schedule.txt")
tester.packets_per_injection = 2

# Example 4: Mixed schedule
tester = GarnetSyntheticTraffic()
tester.manual_injection = True
periodic = create_periodic_injection_schedule(100, 200, 5)
bursts = create_burst_injection_schedule([50, 350], 3, 1)
tester.injection_times = create_custom_injection_schedule(periodic, bursts)
tester.packets_per_injection = 1
"""