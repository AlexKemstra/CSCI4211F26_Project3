#!/usr/bin/env python

# Fall 2026 CSCI 4211: Introduction to Computer Networks

# This program serves as a script that constructs Topology B.
# It was written in Python v3.

from mininet.cli import CLI
from mininet.net import Mininet
from mininet.link import TCLink
from mininet.topo import Topo
from mininet.log import setLogLevel
from mininet.node import RemoteController

class AssignmentNetworks(Topo):
    def __init__(self, **opts):
        Topo.__init__(self, **opts)
        
        # Link performance parameters based on their level in the topology.
        # See Section 5 of the project instructions to better understand what
        # these levels mean. 

        # NOTE: Do NOT modify these parameters. Only use them when you 
        # construct the Topology B below.
        lvl1_bw = 150
        lvl2_bw = 65
        lvl3_bw = 20

        lvl1_delay = '45ms'
        lvl2_delay = '25ms'
        lvl3_delay = '10ms'

        # TODO: Build Topology B starting here. See Section 5 of the project
        # instructions to know what the topology should look like. Also, make
        # sure to use topology-a.py as a guide when implementing this file.

 
        
if (__name__ == '__main__'):
    setLogLevel( 'info' )

    topo = AssignmentNetworks()
    # TODO: For Section 6.4 only, comment OUT the following code line to test
    # your self-learning Ethernet switch.
    net = Mininet(topo = topo, link = TCLink, autoSetMacs = True, autoStaticArp = True)
    # TODO: For Section 6.4 only, comment IN the following code line to test 
    # your self-learning Ethernet switch.
    #net = Mininet(controller = RemoteController, topo = topo, link = TCLink, autoSetMacs = True, autoStaticArp = True)
    
    # Run network
    net.start()
    CLI( net )
    net.stop()