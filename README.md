# ITS 2300 - ENE Labs

Lab write-ups for ITS 2300 that run entirely in **ENE**, the ECT Network
Emulator, at <https://www.its.ohio.edu/ene>. Nothing to install: ENE is a
browser application, so a student needs a browser and the lab's starting-point
link.

Each lab is one folder holding its `README.md` plus an `images/` directory with
the Draw.io source and the exported PNG of that lab's topology. Folders are
named for their topic rather than their position in the schedule, so
resequencing the course does not break any paths or links.

## The labs

Listed in the order they are taught. Later labs assume the addressing habits
and the tooling from the earlier ones.

| Lab | What it covers |
| --- | --- |
| [Router Setup and ARP](router-setup-and-arp/) | Router interfaces and host adapters, basic configuration and testing tools, packet capture, and how a host turns an IP address into a MAC address |
| [IPv4 Subnetting](ipv4-subnetting/) | Splitting a network into LAN segments, client and router addressing, static routes, and NAT masquerade |
| [DHCP - Client and Server](dhcp-client-and-server/) | Serving a LAN pool from a router, watching DORA and lease renewal in a capture, and reserving addresses by excluding them from the pool |
| [NAT and NMap](nat-and-nmap/) | Source NAT and inbound port forwarding, reading a translation before and after the rewrite, and host and service discovery by hand |
| [Domain Name Service](dns-caching-resolver/) | Standing up a forwarding DNS server, handing it to clients over DHCP, authoritative zones and records of your own, and what a cache does to the second lookup |
| [Network Tunnels](vlans-and-vpn-tunnels/) | What a tunnel is, an 802.1Q VLAN trunk with router-on-a-stick inter-VLAN routing, a client-to-site WireGuard VPN, and telling an outer header from its inner payload in a capture |
| [Wireless Networks](wifi-site-survey-and-design/) | Reading a floor plan as an RF problem, running a site survey, placing a second AP to close a coverage hole, channel planning against co-channel interference, and mapping multiple SSIDs onto VLANs |
| [Static Routing](static-routing/) | A two-router network where one segment is unreachable until you say how to get there, seen in the route table and on the wire before and after |
| [Firewalls](firewall-rules/) | An interface-based, first-match rule table over three internal networks, turning a written security policy into ordered allow and deny rules |

## Starting points

Most of the labs open with a **Pre-Lab - ENE Starting Point** section carrying
a link that loads a pre-built project: devices placed, named, and wired,
Advanced mode on, and **nothing configured**. Students spend lab time on
addressing and services instead of cabling, and everyone starts from the same
topology, which makes a broken lab far easier to diagnose. Router Setup and ARP
is the exception and still builds its canvas from the palette.

Two things to tell students about those links:

- A **Submission link detected** dialog always appears. Choose **Open in a new
  project**. It fires even on a browser that has never run ENE, because ENE
  keeps an empty project of its own open.
- Stay on one browser on one machine for the whole lab. ENE autosaves into
  browser storage, which is scoped per origin, so opening the app from a
  different address makes prior work look like it vanished. Every link in these
  write-ups points at `www.its.ohio.edu/ene` for that reason.

## Lab Network Conventions

Every lab restates these, and they hold for all addressing work in the course.

- **A.** The default gateway (router) uses the last usable address in the IP network.
- **B.** All other static assigned IPs, including routers that are not the default gateway, start at the beginning of the range.
- **C.** DHCP pools sit between the statically addressed clients and the default gateway.
- **D.** Unless stated otherwise, use these DNS name servers: 132.235.132.73, 132.235.132.79

> [!NOTE]
> **Usable** means every address in the network except the network address (all host bits 0) and the broadcast address (all host bits 1). ENE will not put either one on an interface or at either end of a DHCP pool. Two prefix lengths have neither, and ENE accepts every address in them with a warning: a **/31** holds two usable addresses for a point-to-point link between exactly two devices (RFC 3021), and a **/32** is a single-address host route (RFC 4632) with no neighbors on its link.
