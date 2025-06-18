# from m5.params import *
# from m5.objects import *

# from m5.objects import GarnetNetwork, GarnetExtLink, GarnetIntLink, \
#                         GarnetRouter, GarnetNetworkInterface

# class GarnetMesh(GarnetNetwork):

#     def __init__(self, ruby_system):
#         super().__init__()
#         self.ruby_system = ruby_system

#     def connectControllers(self, controllers, ncpu):
#         num_routers = 64  # 8x8 grid
#         num_rows = 8
#         num_columns = 8
#         nodes = controllers

#         link_latency = 8
#         router_latency = 1

#         cntrls_per_router, remainder = divmod(len(nodes), num_routers)
#         assert(num_rows > 0 and num_rows <= num_routers)
#         assert(num_columns * num_rows == num_routers)

#         self.routers = [GarnetRouter(router_id=i, latency=router_latency) \
#             for i in range(num_routers)]

#         link_count = 0
#         network_nodes = []
#         remainder_nodes = []
#         for node_index in range(len(nodes)):
#             if node_index < (len(nodes) - remainder):
#                 network_nodes.append(nodes[node_index])
#             else:
#                 remainder_nodes.append(nodes[node_index])

#         ext_links = []
#         for (i, n) in enumerate(network_nodes):
#             cntrl_level, router_id = divmod(i, num_routers)
#             assert(cntrl_level < cntrls_per_router)
#             ext_links.append(GarnetExtLink(link_id=link_count, ext_node=n,
#                                     int_node=self.routers[router_id],
#                                     latency=link_latency))
#             link_count += 1

#         if len(remainder_nodes) >= 4:  # Ensure there are enough remainder nodes
#             dir_cntr_1 = remainder_nodes.pop(-1)  # Directory Controller 1
#             dir_cntr_2 = remainder_nodes.pop(-1)  # Directory Controller 2
#             l2_shared_1 = remainder_nodes.pop(-1)  # L2 Cache 1
#             l2_shared_2 = remainder_nodes.pop(-1)  # L2 Cache 2

#             if remainder_nodes:  # If there are any extra nodes
#                print(f"Warning: {len(remainder_nodes)} extra remainder nodes are present and will be unused.")
#         else:
#             raise ValueError(f"Not enough remainder nodes available! Expected at least 4, got {len(remainder_nodes)}")

#         ext_links.append(
#             GarnetExtLink(
#                 link_id=link_count,
#                 ext_node=l2_shared_1,
#                 int_node=self.routers[0],  # Connecting to router 0
#                 latency=link_latency,
#             )
#         )
#         link_count += 1

#         ext_links.append(
#             GarnetExtLink(
#                 link_id=link_count,
#                 ext_node=l2_shared_2,
#                 int_node=self.routers[-1],  # Connecting to the last router
#                 latency=link_latency,
#             )
#         )
#         link_count += 1

#         ext_links.append(
#             GarnetExtLink(
#                 link_id=link_count,
#                 ext_node=dir_cntr_1,
#                 int_node=self.routers[0],  # Connecting to router 0
#                 latency=link_latency,
#             )
#         )
#         link_count += 1

#         ext_links.append(
#             GarnetExtLink(
#                 link_id=link_count,
#                 ext_node=dir_cntr_2,
#                 int_node=self.routers[-1],  # Connecting to the last router
#                 latency=link_latency,
#             )
#         )

#         self.ext_links = ext_links

#         self.netifs = [GarnetNetworkInterface(id=i) \
#                     for (i,n) in enumerate(self.ext_links)]

#         int_links = []

#         # # East output to West input links (weight = 1)
#         # for row in range(num_rows):
#         #     for col in range(num_columns):
#         #         if (col + 1 < num_columns):
#         #             east_out = col + (row * num_columns)
#         #             west_in = (col + 1) + (row * num_columns)
#         #             int_links.append(GarnetIntLink(link_id=link_count,
#         #                                      src_node=self.routers[east_out],
#         #                                      dst_node=self.routers[west_in],
#         #                                      src_outport="East",
#         #                                      dst_inport="West",
#         #                                      latency=link_latency,
#         #                                      weight=1))
#         #             link_count += 1

#         # # West output to East input links (weight = 1)
#         # for row in range(num_rows):
#         #     for col in range(num_columns):
#         #         if (col + 1 < num_columns):
#         #             east_in = col + (row * num_columns)
#         #             west_out = (col + 1) + (row * num_columns)
#         #             int_links.append(GarnetIntLink(link_id=link_count,
#         #                                      src_node=self.routers[west_out],
#         #                                      dst_node=self.routers[east_in],
#         #                                      src_outport="West",
#         #                                      dst_inport="East",
#         #                                      latency=link_latency,
#         #                                      weight=1))
#         #             link_count += 1

#         # # South output to North input links (weight = 2)
#         # for col in range(num_columns):
#         #     for row in range(num_rows):
#         #         if (row + 1 < num_rows):
#         #             north_in = col + (row * num_columns)
#         #             south_out = col + ((row + 1) * num_columns)
#         #             int_links.append(GarnetIntLink(link_id=link_count,
#         #                                      src_node=self.routers[south_out],
#         #                                      dst_node=self.routers[north_in],
#         #                                      src_outport="South",
#         #                                      dst_inport="North",
#         #                                      latency=link_latency,
#         #                                      weight=2))
#         #             link_count += 1

#         #         # North output to South input links (weight = 2)
#         # for col in range(num_columns):
#         #     for row in range(num_rows):
#         #         if (row + 1 < num_rows):
#         #             north_out = col + (row * num_columns)
#         #             south_in = col + ((row + 1) * num_columns)
#         #             int_links.append(GarnetIntLink(link_id=link_count,
#         #                                      src_node=self.routers[north_out],
#         #                                      dst_node=self.routers[south_in],
#         #                                      src_outport="North",
#         #                                      dst_inport="South",
#         #                                      latency=link_latency,
#         #                                      weight=2))
#         #             link_count += 1

#         # East output to West input links (weight = 1)
#         for row in range(num_rows):
#             for col in range(num_columns):
#                 if (col + 1 < num_columns):
#                     east_out = col + (row * num_columns)
#                     west_in = (col + 1) + (row * num_columns)
#                     int_links.append(GarnetIntLink(link_id=link_count,
#                                              src_node=self.routers[east_out],
#                                              dst_node=self.routers[west_in],
#                                              src_outport="East",
#                                              dst_inport="West",
#                                              latency=link_latency,
#                                              weight=1))
#                     link_count += 1

#         # West output to East input links (weight = 1)
#         for row in range(num_rows):
#             for col in range(num_columns):
#                 if (col + 1 < num_columns):
#                     east_in = col + (row * num_columns)
#                     west_out = (col + 1) + (row * num_columns)
#                     int_links.append(GarnetIntLink(link_id=link_count,
#                                              src_node=self.routers[west_out],
#                                              dst_node=self.routers[east_in],
#                                              src_outport="West",
#                                              dst_inport="East",
#                                              latency=link_latency,
#                                              weight=1))
#                     link_count += 1


#                 # South output to North input links (weight = 2)
#         for col in range(num_columns):
#             for row in range(num_rows):
#                 if (row + 1 < num_rows):
#                     north_in = col + (row * num_columns)
#                     south_out = col + ((row + 1) * num_columns)
#                     int_links.append(GarnetIntLink(link_id=link_count,
#                                              src_node=self.routers[south_out],
#                                              dst_node=self.routers[north_in],
#                                              src_outport="South",
#                                              dst_inport="North",
#                                              latency=link_latency,
#                                              weight=2))
#                     link_count += 1

#                 # North output to South input links (weight = 2)
#         for col in range(num_columns):
#             for row in range(num_rows):
#                 if (row + 1 < num_rows):
#                     north_out = col + (row * num_columns)
#                     south_in = col + ((row + 1) * num_columns)
#                     int_links.append(GarnetIntLink(link_id=link_count,
#                                              src_node=self.routers[north_out],
#                                              dst_node=self.routers[south_in],
#                                              src_outport="North",
#                                              dst_inport="South",
#                                              latency=link_latency,
#                                              weight=2))
#                     link_count += 1
#         self.int_links = int_links


from m5.objects import *
from m5.objects import (
    GarnetExtLink,
    GarnetIntLink,
    GarnetNetwork,
    GarnetNetworkInterface,
    GarnetRouter,
)
from m5.params import *


class GarnetMesh(GarnetNetwork):

    def __init__(self, ruby_system):
        super().__init__()
        self.ruby_system = ruby_system

    def connectControllers(self, controllers, ncpu):
        num_routers = 64  # 8x8 grid
        num_rows = 8
        num_columns = 8
        nodes = controllers

        link_latency = 8
        router_latency = 1

        cntrls_per_router, remainder = divmod(len(nodes), num_routers)
        assert num_rows > 0 and num_rows <= num_routers
        assert num_columns * num_rows == num_routers

        self.routers = [
            GarnetRouter(router_id=i, latency=router_latency)
            for i in range(num_routers)
        ]

        link_count = 0
        network_nodes = []
        remainder_nodes = []

        # First ncpu nodes (L1 controllers) get mapped one per router
        for node_index in range(len(nodes)):
            if node_index < ncpu:  # Use ncpu instead of hardcoded 64
                network_nodes.append(nodes[node_index])
            else:
                remainder_nodes.append(nodes[node_index])

        ext_links = []

        # Connect L1 controllers - one per router
        for i, n in enumerate(network_nodes):
            ext_links.append(
                GarnetExtLink(
                    link_id=link_count,
                    ext_node=n,
                    int_node=self.routers[i],
                    latency=link_latency,
                )
            )
            link_count += 1

        # More flexible handling of remainder nodes
        # Instead of expecting exactly 4, distribute all remainder nodes
        print(
            f"Connecting {len(remainder_nodes)} remainder nodes (L2, Directory, DMA controllers)"
        )

        # Strategy: Connect remainder nodes to corner and edge routers for better distribution
        # Priority locations: corners first, then middle of edges
        preferred_routers = [
            0,  # Top-left corner
            num_columns - 1,  # Top-right corner
            num_routers - num_columns,  # Bottom-left corner
            num_routers - 1,  # Bottom-right corner
            num_columns // 2,  # Top middle
            num_routers - num_columns // 2 - 1,  # Bottom middle
            num_columns * (num_rows // 2),  # Left middle
            num_columns * (num_rows // 2 + 1) - 1,  # Right middle
        ]

        # If we have more remainder nodes than preferred positions,
        # cycle through all edge routers
        edge_routers = []
        # Top and bottom edges
        for col in range(num_columns):
            edge_routers.append(col)  # Top edge
            edge_routers.append(num_routers - num_columns + col)  # Bottom edge
        # Left and right edges (excluding corners to avoid duplicates)
        for row in range(1, num_rows - 1):
            edge_routers.append(row * num_columns)  # Left edge
            edge_routers.append((row + 1) * num_columns - 1)  # Right edge

        # Remove duplicates while preserving order
        seen = set()
        unique_edge_routers = []
        for r in edge_routers:
            if r not in seen:
                seen.add(r)
                unique_edge_routers.append(r)

        # Connect remainder nodes
        for i, node in enumerate(remainder_nodes):
            if i < len(preferred_routers):
                router_id = preferred_routers[i]
            else:
                # Use edge routers, cycling if necessary
                router_id = unique_edge_routers[
                    (i - len(preferred_routers)) % len(unique_edge_routers)
                ]

            ext_links.append(
                GarnetExtLink(
                    link_id=link_count,
                    ext_node=node,
                    int_node=self.routers[router_id],
                    latency=link_latency,
                )
            )
            link_count += 1

        self.ext_links = ext_links

        self.netifs = [
            GarnetNetworkInterface(id=i)
            for (i, n) in enumerate(self.ext_links)
        ]

        int_links = []

        # East output to West input links (weight = 1)
        for row in range(num_rows):
            for col in range(num_columns):
                if col + 1 < num_columns:
                    east_out = col + (row * num_columns)
                    west_in = (col + 1) + (row * num_columns)
                    int_links.append(
                        GarnetIntLink(
                            link_id=link_count,
                            src_node=self.routers[east_out],
                            dst_node=self.routers[west_in],
                            src_outport="East",
                            dst_inport="West",
                            latency=link_latency,
                            weight=1,
                        )
                    )
                    link_count += 1

        # West output to East input links (weight = 1)
        for row in range(num_rows):
            for col in range(num_columns):
                if col + 1 < num_columns:
                    east_in = col + (row * num_columns)
                    west_out = (col + 1) + (row * num_columns)
                    int_links.append(
                        GarnetIntLink(
                            link_id=link_count,
                            src_node=self.routers[west_out],
                            dst_node=self.routers[east_in],
                            src_outport="West",
                            dst_inport="East",
                            latency=link_latency,
                            weight=1,
                        )
                    )
                    link_count += 1

        # South output to North input links (weight = 2)
        for col in range(num_columns):
            for row in range(num_rows):
                if row + 1 < num_rows:
                    north_in = col + (row * num_columns)
                    south_out = col + ((row + 1) * num_columns)
                    int_links.append(
                        GarnetIntLink(
                            link_id=link_count,
                            src_node=self.routers[south_out],
                            dst_node=self.routers[north_in],
                            src_outport="South",
                            dst_inport="North",
                            latency=link_latency,
                            weight=2,
                        )
                    )
                    link_count += 1

        # North output to South input links (weight = 2)
        for col in range(num_columns):
            for row in range(num_rows):
                if row + 1 < num_rows:
                    north_out = col + (row * num_columns)
                    south_in = col + ((row + 1) * num_columns)
                    int_links.append(
                        GarnetIntLink(
                            link_id=link_count,
                            src_node=self.routers[north_out],
                            dst_node=self.routers[south_in],
                            src_outport="North",
                            dst_inport="South",
                            latency=link_latency,
                            weight=2,
                        )
                    )
                    link_count += 1

        self.int_links = int_links
