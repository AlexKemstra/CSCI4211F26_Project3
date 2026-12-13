#!/usr/bin/env python

# Fall 2026 CSCI 4211: Introduction to Computer Networks

# This program serves as the SDN controller for the Ethernet-based
# self-learning switches. It was written in Python v3.

from pox.core import core
import pox.openflow.libopenflow_01 as of
import re

# Even a simple usage of the logger is much nicer than print statements!
log = core.getLogger()

flood_counter = 0
packets_received = 0

# A dictionary of switch tables. Each switch table maps a host MAC address to
# the switch port that reaches that host.
switch_tables = {}


def _send_packet(event, output_port):
  '''
  Send the original packet out a specific switch port.
  '''
  message = of.ofp_packet_out(data = event.ofp)
  message.actions.append(of.ofp_action_output(port = output_port))
  event.connection.send(message)


def _install_flow_rule(event, match, output_port):
  '''
  Install a flow rule for a specific output port.
  '''
  message = of.ofp_flow_mod()
  message.match = match
  message.actions.append(of.ofp_action_output(port = output_port))
  event.connection.send(message)


def _handle_PacketIn(event):
  '''
  Handle an OFPacketIn message that a switch has sent to the controller 
  because the switch doesn't have a matching rule for the packet it received.
  '''
  global flood_counter
  global packets_received
  packets_received += 1
  log.info('Number of packets received so far: {}'.format(packets_received))
  
  # Extract the port the packet came in on for the switch that's contacting 
  # the controller.
  packet_input_port = event.port

  # Extract the number of ports attached to the sending switch except for 
  # the packet's input port. This variable should be used when updating your 
  # global flood counter.
  other_ports = len(event.connection.ports) - 2

  # Use POX to parse the packet.
  packet = event.parsed

  # Extract the packet's source and destination MAC addresses.
  src_mac = str(packet.src)
  dst_mac = str(packet.dst)

  # Packets with a destination MAC address that starts with "33:33:" are
  # invalid, so they're immediately dropped by the controller.
  pattern = r"33:33:"
  match = re.search(pattern, dst_mac) 
  if match:
    return

  # Extract the sending switch's ID.
  switch_ID = str(event.connection.dpid) + str(event.connection.ID)
  
  # This line of code prints information about packets that are sent to the 
  # controller.
  log.info('Packet has arrived: SRCMAC:{} DSTMAC:{} from switch:{} in-port:{}'.format(src_mac, dst_mac, switch_ID, packet_input_port))

  switch_table = switch_tables.setdefault(switch_ID, {})
  switch_table.setdefault(src_mac, packet_input_port)

  destination_port = switch_table.get(dst_mac)
  if destination_port is not None:
    if packet_input_port == destination_port:
      return

    # The following code was from Part 4 of Section 6.3. It installed a rule
    # that matched all fields of the packet.
    # match = of.ofp_match.from_packet(packet, event.port)
    # _install_flow_rule(event, match, destination_port)
    # _send_packet(event, destination_port)

    # Install two rules that match only on source and destination MAC addresses.
    forward_match = of.ofp_match(dl_src = packet.src, dl_dst = packet.dst)
    reverse_match = of.ofp_match(dl_src = packet.dst, dl_dst = packet.src)
    _install_flow_rule(event, forward_match, destination_port)
    _install_flow_rule(event, reverse_match, packet_input_port)
    _send_packet(event, destination_port)
    return

  # Flood the packet without installing a rule.
  message = of.ofp_packet_out(data = event.ofp)
  message.actions.append(of.ofp_action_output(port = of.OFPP_FLOOD))
  event.connection.send(message)
  flood_counter += other_ports
  log.info('Number of flooded messages so far: {}'.format(flood_counter))



def launch ():
  core.openflow.addListenerByName("PacketIn", _handle_PacketIn)
  log.info("Pair-Learning switch running.")