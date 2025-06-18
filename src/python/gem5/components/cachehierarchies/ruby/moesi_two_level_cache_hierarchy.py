# from m5.objects import (
#     RubyPortProxy,
#     RubySequencer,
#     RubySystem,
# )

# from ....coherence_protocol import CoherenceProtocol
# from ....isas import ISA
# from ....utils.requires import requires
# from ...boards.abstract_board import AbstractBoard
# from ..abstract_two_level_cache_hierarchy import AbstractTwoLevelCacheHierarchy
# from .abstract_ruby_cache_hierarchy import AbstractRubyCacheHierarchy
# from .caches.mesi_two_level.directory import Directory
# from .caches.mesi_two_level.l1_cache import L1Cache
# from .caches.mesi_two_level.l2_cache import L2Cache
# from .topologies.garnet_mesh import GarnetMesh

# class MOESITwoLevelCacheHierarchy(
#     AbstractRubyCacheHierarchy, AbstractTwoLevelCacheHierarchy
# ):
#     def __init__(self,
#         l1i_size: str, l1i_assoc: str,
#         l1d_size: str, l1d_assoc: str,
#         l2_size: str, l2_assoc: str,
#         num_l2_banks: int,
#     ):
#         AbstractRubyCacheHierarchy.__init__(self=self)
#         AbstractTwoLevelCacheHierarchy.__init__(self,
#             l1i_size=l1i_size, l1i_assoc=l1i_assoc,
#             l1d_size=l1d_size, l1d_assoc=l1d_assoc,
#             l2_size=l2_size, l2_assoc=l2_assoc,
#         )
#         self._num_l2_banks = num_l2_banks

#     def incorporate_cache(self, board: AbstractBoard) -> None:
#         requires(coherence_protocol_required=CoherenceProtocol.MESI_TWO_LEVEL)

#         cache_line_size = board.get_cache_line_size()
#         self.ruby_system = RubySystem()

#         self.ruby_system.number_of_virtual_networks = 3
#         self.ruby_system.network = GarnetMesh(self.ruby_system)
#         self.ruby_system.network.number_of_virtual_networks = 3

#         self._l1_controllers = []
#         for i, core in enumerate(board.get_processor().get_cores()):
#             cache = L1Cache(
#                 self._l1i_size, self._l1i_assoc,
#                 self._l1d_size, self._l1d_assoc,
#                 self.ruby_system.network, core,
#                 self._num_l2_banks, cache_line_size,
#                 board.processor.get_isa(),
#                 board.get_clock_domain(),
#             )

#             cache.sequencer = RubySequencer(
#                 version=i,
#                 dcache=cache.L1Dcache,
#                 clk_domain=cache.clk_domain
#             )
#             # added Pravar:
#             cache.sequencer.ruby_system = self.ruby_system

#             if board.has_io_bus():
#                 cache.sequencer.connectIOPorts(board.get_io_bus())

#             cache.ruby_system = self.ruby_system

#             core.connect_icache(cache.sequencer.in_ports)
#             core.connect_dcache(cache.sequencer.in_ports)
#             core.connect_walker_ports(
#                 cache.sequencer.in_ports, cache.sequencer.in_ports
#             )

#             if board.get_processor().get_isa() == ISA.X86:
#                 core.connect_interrupt(
#                     cache.sequencer.interrupt_out_port,
#                     cache.sequencer.in_ports
#                 )
#             else:
#                 core.connect_interrupt()

#             self._l1_controllers.append(cache)

#         self._l2_controllers = [
#             L2Cache(self._l2_size, self._l2_assoc,
#                     self.ruby_system.network, self._num_l2_banks,
#                     cache_line_size)
#             for _ in range(self._num_l2_banks)
#         ]
#         for cache in self._l2_controllers:
#             cache.ruby_system = self.ruby_system

#         self._directory_controllers = [
#             Directory(self.ruby_system.network, cache_line_size, rng, port)
#             for rng, port in board.get_mem_ports()
#         ]
#         for d in self._directory_controllers:
#             d.ruby_system = self.ruby_system

#         self.ruby_system.l1_controllers = self._l1_controllers
#         self.ruby_system.l2_controllers_1 = self._l2_controllers
#         self.ruby_system.directory_controllers = self._directory_controllers
#         self.ruby_system.num_of_sequencers = len(self._l1_controllers)

#         self.ruby_system.network.connectControllers(
#             self._l1_controllers + self._l2_controllers + self._directory_controllers,
#             len(board.get_processor().get_cores())
#         )

#         self.ruby_system.sys_port_proxy = RubyPortProxy()
#         # added Pravar:
#         self.ruby_system.sys_port_proxy.ruby_system = self.ruby_system

#         board.connect_system_port(self.ruby_system.sys_port_proxy.in_ports)


from m5.objects import (
    DMASequencer,
    RubyPortProxy,
    RubySequencer,
    RubySystem,
)

from ....coherence_protocol import CoherenceProtocol
from ....isas import ISA
from ....utils.requires import requires
from ...boards.abstract_board import AbstractBoard
from ..abstract_two_level_cache_hierarchy import AbstractTwoLevelCacheHierarchy
from .abstract_ruby_cache_hierarchy import AbstractRubyCacheHierarchy
from .caches.mesi_two_level.directory import Directory
from .caches.mesi_two_level.dma_controller import DMAController
from .caches.mesi_two_level.l1_cache import L1Cache
from .caches.mesi_two_level.l2_cache import L2Cache
from .topologies.garnet_mesh import GarnetMesh


class MOESITwoLevelCacheHierarchy(
    AbstractRubyCacheHierarchy, AbstractTwoLevelCacheHierarchy
):
    def __init__(
        self,
        l1i_size: str,
        l1i_assoc: str,
        l1d_size: str,
        l1d_assoc: str,
        l2_size: str,
        l2_assoc: str,
        num_l2_banks: int,
    ):
        AbstractRubyCacheHierarchy.__init__(self=self)
        AbstractTwoLevelCacheHierarchy.__init__(
            self,
            l1i_size=l1i_size,
            l1i_assoc=l1i_assoc,
            l1d_size=l1d_size,
            l1d_assoc=l1d_assoc,
            l2_size=l2_size,
            l2_assoc=l2_assoc,
        )
        self._num_l2_banks = num_l2_banks

    def incorporate_cache(self, board: AbstractBoard) -> None:
        requires(coherence_protocol_required=CoherenceProtocol.MESI_TWO_LEVEL)

        cache_line_size = board.get_cache_line_size()
        self.ruby_system = RubySystem()

        self.ruby_system.number_of_virtual_networks = 3
        self.ruby_system.network = GarnetMesh(self.ruby_system)
        self.ruby_system.network.number_of_virtual_networks = 3

        self._l1_controllers = []
        for i, core in enumerate(board.get_processor().get_cores()):
            cache = L1Cache(
                self._l1i_size,
                self._l1i_assoc,
                self._l1d_size,
                self._l1d_assoc,
                self.ruby_system.network,
                core,
                self._num_l2_banks,
                cache_line_size,
                board.processor.get_isa(),
                board.get_clock_domain(),
            )

            cache.sequencer = RubySequencer(
                version=i,
                dcache=cache.L1Dcache,
                clk_domain=cache.clk_domain,
                ruby_system=self.ruby_system,
            )

            if board.has_io_bus():
                cache.sequencer.connectIOPorts(board.get_io_bus())

            cache.ruby_system = self.ruby_system

            core.connect_icache(cache.sequencer.in_ports)
            core.connect_dcache(cache.sequencer.in_ports)
            core.connect_walker_ports(
                cache.sequencer.in_ports, cache.sequencer.in_ports
            )

            if board.get_processor().get_isa() == ISA.X86:
                core.connect_interrupt(
                    cache.sequencer.interrupt_out_port,
                    cache.sequencer.in_ports,
                )
            else:
                core.connect_interrupt()

            self._l1_controllers.append(cache)

        self._l2_controllers = [
            L2Cache(
                self._l2_size,
                self._l2_assoc,
                self.ruby_system.network,
                self._num_l2_banks,
                cache_line_size,
            )
            for _ in range(self._num_l2_banks)
        ]
        for cache in self._l2_controllers:
            cache.ruby_system = self.ruby_system

        self._directory_controllers = [
            Directory(self.ruby_system.network, cache_line_size, range, port)
            for range, port in board.get_mem_ports()
        ]
        for dir in self._directory_controllers:
            dir.ruby_system = self.ruby_system

        # Add DMA controllers
        self._dma_controllers = []
        if board.has_dma_ports():
            dma_ports = board.get_dma_ports()
            for i, port in enumerate(dma_ports):
                ctrl = DMAController(self.ruby_system.network, cache_line_size)
                ctrl.dma_sequencer = DMASequencer(
                    version=i,
                    in_ports=port,
                    ruby_system=self.ruby_system,
                )
                self._dma_controllers.append(ctrl)
                ctrl.ruby_system = self.ruby_system

        # Update num_of_sequencers to include DMA controllers
        self.ruby_system.num_of_sequencers = len(self._l1_controllers) + len(
            self._dma_controllers
        )

        self.ruby_system.l1_controllers = self._l1_controllers
        # Note: MESI uses l2_controllers, but your code uses l2_controllers_1
        self.ruby_system.l2_controllers_1 = self._l2_controllers
        self.ruby_system.directory_controllers = self._directory_controllers

        if len(self._dma_controllers) != 0:
            self.ruby_system.dma_controllers = self._dma_controllers

        # Connect all controllers including DMA
        self.ruby_system.network.connectControllers(
            self._l1_controllers
            + self._l2_controllers
            + self._directory_controllers
            + self._dma_controllers,
            len(board.get_processor().get_cores()),
        )

        # Set up proxy port
        self.ruby_system.sys_port_proxy = RubyPortProxy(
            ruby_system=self.ruby_system
        )
        board.connect_system_port(self.ruby_system.sys_port_proxy.in_ports)
