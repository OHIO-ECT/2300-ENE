# Network Tunnels: VLANs and Client-to-Site VPN

## Goals
- Explain what a **tunnel** is: one network's traffic carried inside another network's traffic, with an **outer** header that gets it delivered and an **inner** header that says what it really is
- Build and verify an 802.1Q **VLAN trunk** with router-on-a-stick inter-VLAN routing - a Layer 2 tunnel across a single trusted wire
- Build and verify a **client-to-site (remote access) WireGuard VPN** - a Layer 3 tunnel from one host across the untrusted Internet
- Read tunnel traffic in a packet capture and tell the outer header from the inner payload
- Apply troubleshooting methods to injected faults in both parts
- Provide answers for all **Lab Report Questions** in the LMS

## Resources
- **ENE, the Educational Network Emulator: <https://www.its.ohio.edu/ene>** - both parts run here. Nothing is installed.
- ENE documentation: [Student Guide](https://www.its.ohio.edu/ene/docs/student.html) and [Faculty / Power-User Guide](https://www.its.ohio.edu/ene/docs/index.html)
- Configuration and addressing practice from previous labs (DHCP, NAT, static routing)
- The this weeks readings on Tunnels, VLANs and VPNs
- Built-in ENE examples you can open from the toolbar **Scenarios** menu while you work: *Advanced 1* (Basic VLANs) and *Complex 15-18* (remote-access clients)
- Lab notebook

## Working in ENE

Both parts of the lab experience are completed in the browser at <https://www.its.ohio.edu/ene>. Each part is its own ENE project, pre-built up to the point where the actual lesson starts, so you are not spending your lab session dragging icons around.

**Jump straight to a part:**

- [**Part 1**](#part-1) - VLANs, 802.1Q trunking and inter-VLAN routing
  - [**Part 1 Pre-Lab**](#part-1-pre-lab) - Pre-lab
- [**Part 2**](#part-2) - WireGuard client-to-site (remote access) VPN
  - [**Part 2 Pre-Lab**](#part-2-pre-lab) - Pre-lab

### The controls you will use

| To do this | Do this |
|---|---|
| Configure a router or firewall | **Double-click** it. Tabs: Interfaces, Services, NAT, Routing, Tunnels, Tables. Changes are a draft until you press **Apply**. |
| Run commands on a router | Same modal, expand **Diagnostics** at the bottom. Prompt looks like `R1>`. Type `?` for the list. |
| Configure a switch | **Double-click** it. The **Ports** tab is a table: Port / Mode / VLAN / Allowed / Native / Description. |
| Use a PC or server | **Double-click** it - a Linux-style terminal opens in the bottom panel. Type `help`. |
| Run the VPN client on a host | **Right-click** the host and pick **VPN client**, or type `vpn` in its terminal. |
| Capture packets on a wire | **Right-click the link** and pick **Sniff**. Filter box takes Wireshark-style expressions (`icmp`, `vlan == 20`, `udp.port == 1194`, `ip.src == 10.0.0.0/8`). |
| Copy capture rows as text | Click a row to select it, **Ctrl+click** to add or remove one, **Shift+click** for a range, or **Ctrl+A** for every row the filter is showing. Then **Ctrl+C** or the **Copy** button. You get tab-separated text with a header line, ready to paste. With nothing selected, Copy takes every visible row. |
| See which Internet hosts exist | Toolbar **Destinations** button. Anything not listed there will not resolve or answer. |
| Save your work for submission | **&#9776; -> Share -> Generate URL/State**, then **URL** and **Copy**. |
| Screenshot the topology | **&#9776; -> Share -> Save PNG**. |

### One thing about the simulator you must understand before Part 2

ENE draws the Internet as a **cloud**. Only the addresses an ISP actually lists as Internet destinations (8.8.8.8, 1.1.1.1 and the like) answer; anything else gets no reply. A private (RFC 1918) address is never sent out at all: the router at the edge of your network drops a packet addressed to one instead of handing it to the ISP. That means **before you build your tunnel, a ping from home to a private address at the office gets no replies, and the packet never leaves your home network.**

So in Part 2, judge reachability by *where the packet went*:

- Watch the animated packet on the canvas. Before the tunnel it reaches your home router and stops. After the tunnel it walks all the way to the far host.
- Run `traceroute`. Before the tunnel the only hop that answers is your home router, followed by `* * *`. After the tunnel you get the tunnel.
- Sniff the link between your home router and the ISP. Before the tunnel there is nothing addressed to the far site on it.

This is what the real Internet does with a packet addressed to a private office address such as `<HQ-Server>`: RFC 1918 addresses are not routable on the public Internet, so the packet cannot get there across it. In ENE the edge router drops it; on a real network the ISP drops it at its border if the router does not. The lesson is the same either way, and one of the Lab Report Questions asks you to explain it.

<a id="part-1"></a>

# Part 1 - Layer 2 Tunnels: VLANs and 802.1Q Trunking

### ENE Start Point Open a project named **Tunnels 1 - VLANs**. If you are asked, choose *Open in a new project*.<br>
**[Tunnels - Part 1 project in ENE](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACEgVwQTRwGcGAFJAJwAuDAIzYQAd04A5VBkggWbDtxEMKDAGoAZAILTO4wYYXRa0AGwURtawHYSIu5ACs0GABYAdAA4LIgC0jAHsAB2CcYIBzAE8oUAgYeABjJAQwJBNQULT4kAAPKA8LeDjICgsfAF94AC9g4JQoWi87FxFqGpBk4NZBNH4s7pwASzQEQSg4EE4BsAGp+H5e-v5FkAAzEf40CSQcHCgReE4JEcFkgAt15MjmABN1+vYjk4QmyBEu+7QwEeS0CYANqgEaPBQ-MAAfVoyXw+GgGx8j3gghioXkw16KIKRQs1FKUAo1Ds8EuwU4gmQ6GIZB44h6CC2UTyKCQyUwblcHkg9EgHmcPl0kAAoroQF08PgODwKZhBGFxFKOAB5DYbWaTSCgQqQfFeFyE-neACcZvNFvNPngaSuwTWChQYPuOAwVRqoPBIEhUKQyIsAo8GyM6Mxy2Yq3Euo8PkNIDKIhsZIpVLkmAASmIUsEmSMWdqQCMJgMNuzAXk0IJLrQ8j9OMl+CNQoIRjnMAB1fTiSlIFscgtNzAdaBeGguLwiCwtLMgNmcADWmGgLnHy9XK68Na6SHuToQAFVQlBBPxmGh4Gz+yAuS4eXyLABhSB2EQwOwS+CVy5iAt1htNls2wUHxzAnABFBgT1YedIOCBgyHbGcdz3Q9j1Pc9Z3ZTl3FvXlaEgAARE1RQAIVFHwJS6Hs+3TFZy0gEFCy9H0-XuAM7CDCgfmDeA6xbZBAIQTAWhEzcAHoa3gdh8kEAAJRUFGHUdqHHScWmXDwJQAXW3e4MgQAFwSgjDlRwWUTG6cZI3gcIhG0AhVXVTUhi-H8dSgKcDTsegfN8+g4zKE1VJKEBbXJB1Z2dV1KI9JjMB9Cx7hEM11UIVFQ0wU5ziuKMiljI1qHykByUpalMQQmdGWZPJbMEB8c2qgs3O9QF-2bVshIUBUGEzBhXI-EBoFrVrG3aoCQAAMRGV0KDIOYFi6ahhvrUbBMwHgHwoer+CPLpNN-EaAI69bNtIAaXGWtq1oUDaKAAcTPSkBosS7VuOm7NoAWSiFBJndMkwTQfcEGYWZ7llOyHK4NCzy6WrzPODqhma3VqBNI1aBOQH5UVLohoLXVMfjI5SRmbGFFdDY-vgJaCeaI0Ayxn5MEp6mQH29zXHR4nIBApnMXwYJBAVJouguuneaJsop35zBGyiS42ZeiW+Z55LZYUeXFYG98JZEAKoFVzhyZAQXhcaAaKIltGjSNk2zZFyjcCh8zMABYs1hs+1BHs6UcDVDVK2RvJox8LxqCcPy-OOHnrBEcPCqj3zoGmML7UwJ17hdN1-s9eLfihGM0GgfAbE09KMUy+bPdxSAgqNFwVOTUq0wUKaZrm-h5hrqq81ZLCFBvO98JInkTQIz5JNnYJmYhS5kiPbNIgiqIdnGJ284hAvaHwNHqCQag0pANFK4UW4xgmXLIAjqWoFvOMStTGkPq2+1F+6Bq+4LS9sO5PDeQnuPPUE1xAoBnpie489349GXpgfAOAzwbzilvaE9wTRIBsDYE0IZT7DAvpMeAupG4G25A-FMZUToUDOtmXM+ZQA-0HjhYekBdATX5C4VwIpQHgPilAhkER04KBiBwSIEgkFgnztCCwaAkBIDQPgWg74K6YnPlZK+dgZY83vs3J+mJboPUBAQj+tD+5XiHv-DwT4fCvhjNw2e3o+FL0ESAe0aQog51gJvFq0JYwEGSImJAOCVGjDUYQqAJoiplG0cVchrcQC3W+r9fhJjv4D2vEw-+JF3DUCfLQF6F4eFzwXvw2Bms0CPHdFpXARZ5zAi8TgCgewhI2mGn8AERBmLbzhAiJEOJaqYDQFueAhADptLQB0yRvp-SBh4iAfpCgvxblihIimFAoIIEXC00Z-xxmdOhKxdiQZxDzJAP1LoIzQCQh2RMlBUJErJRNKlY53shziK9A06s4hAnbPaXswuPhi6l1oOXOZLyFlDNNq065fz7kpQ2EfE5Q1c7IJAB8pCULfmTJ3nvA+CKwWnIhRc7x0LJmwsefC55QhMBLWRSs1FFBLhDS2Zc34JLbloIwbQLBlKtQEoGkSq5mLblkqeV7KlChNK0veQypazLiVCu8XcmRciFFKNBeKvl5yMW7NJUlOFeKNUXSlSzBlILvksrGTcxVvj8D+JEIEsVvLBn8u1VahKeryUGt5S9SpdQcz0UYnS2ojTchhLfCQqgcYxHXzaGSI4LgiamQ7PoBgYkGBEA9uwIxMDnGhBqUqF2couphAoKzAtfsA6aigCDA4yyvTBrADYK+y4G70HgNGswRNrgwDbaiqGmAdAppsPBEU6ZNCjrICU5xq80Dr2dn7V2CgHYW3nY5QOWoa04DrZgBtZhm0JtbUTDtvbu2dtXYcBQg7pAMDMAwB8Kp0w8C2toIgIppDkCnRFeBiDz2LtNkLR257K2VmrcwWtniUUNroFfAUJCE1HqmCexDib+2Xr0Neug6aSAUF0ART6RBpCTqcRFYRBxghiN-UW-95smhAaciByAm7t0KAbR4KeupvK31cL249XbkPnoHehhgbGGB3X3CKMg2H2xEAmkQT9mBXEIHceWmUVHl20b7RW+jG6wNbog0GigYAzRXxNC2rRPH+PFUs0mtDKazQME+ndT6JAGAAAoBIjHmAASnkwoUIzAdrRUoxZdTKn-badA7Wqpx80AyTqSiwQIbmm12gD4a0PNoAeFRLF3lRA6QMCzRIe084AA6CAlJjgnJ5WgYlMviA2DmQQZARi1HkPrG0owoidVRWgKmxyiwkGCDupL-WEDAa1JzDoo5-DQBEB4S05oCQ8xjK0DwIhLAgSTi4Y1XU1mng2VfKcXHLCk36DJTAKppAigYKkeBaAbsCEbICBg+wcAMC2PMLQ6HOBeDKyQS493BBICiAwIsxsfiQQB+9-gchYAFaFpD+7ZwdhlfOAwZYEOiwMBzHDvNyRamI4K5WIr-B5xeHq415rrX40dbzN1stVRos7n0oZGGaB3RAA)**<br>
*Tip: **Ctrl+click** (**Cmd+click** on a Mac) or middle-click the link so it opens in a new tab and these instructions stay put.*

## Part 1 Situation

A building has five departments that must not share a network. Everything you have built so far says the answer is five separate networks, which means five separate physical interfaces on the router, one per department.

That works. It is also the most expensive way to solve the problem. Switch ports are cheap; router ports are expensive. Spending a router port on every department stops scaling almost immediately, as a forty-room building would need forty of them.

In this part five segments are built over **one** cable between the switch and the router. The VLAN tag inside the frame, not the wire it rode in on, decides which network a frame belongs to. That is a tunnel: an Ethernet frame wrapped in a tagged Ethernet frame.

![Part 1 starting topology](./images/tunnels-part1.png)

| Device | Already configured | Left for you |
|---|---|---|
| **ISP** (cloud) | Ohio University, network `132.235.160.0/24`, gateway `132.235.160.254` | nothing |
| **R1** (router) | `eth0` = `132.235.160.1/24`, NIC up; default route `0.0.0.0/0` via `132.235.160.254`; `eth1` NIC up | `eth1` trunk + five subinterfaces, five DHCP pools, one NAT rule |
| **SW1** (switch) | 8 ports, every port `access` VLAN 1, cabling done | the VLAN assignment on ports 1-6 |
| **File-Server, PC-Corp, PC-IT, PC-Guest, PC-Mgmt** | all set to **DHCP**, all cabled | nothing - they must get their addresses without you touching them |

Cabling, which you do not need to change:

| SW1 port | Connected to | Will become |
|:---:|---|---|
| 1 | R1 `eth1` | the 802.1Q **trunk** |
| 2 | File-Server | access, VLAN 10 SERVERS |
| 3 | PC-Corp | access, VLAN 20 CORP-CLIENTS |
| 4 | PC-IT | access, VLAN 30 IT-ADMINS |
| 5 | PC-Guest | access, VLAN 40 GUEST-WIFI |
| 6 | PC-Mgmt | access, VLAN 99 MGMT |

<a id="part-1-pre-lab"></a>
## Part 1 - Design (Pre-Lab)

Design a five-segment network with proper IP addressing, subnetting, VLAN assignment, and DHCP planning following established network conventions.

### Lab Network Conventions (aka Local Best Practices) These conventions MUST be used for IP address assignment. They have been in effect for all assignments for the entire semester.
- **A.** Default Gateway (Router) will use the last usable address in the IP Network
- **B.** All other statically assigned IPs (including other routers that are not the default gateway) start at the beginning of the range
- **C.** DHCP pools sit between the statically addressed clients and the Default Gateway
- **D.** Unless stated otherwise use the following DNS name servers: `132.235.9.75`, `132.235.200.41`

> [!NOTE]
> **Usable** means every address in the network except the network address (all host bits 0) and the broadcast address (all host bits 1). ENE will not put either one on an interface or at either end of a DHCP pool. Two prefix lengths have neither, and ENE accepts every address in them with a warning: a **/31** holds two usable addresses for a point-to-point link between exactly two devices (RFC 3021), and a **/32** is a single-address host route (RFC 4632) with no neighbors on its link.

**HINT:** Think about the "goto" subnet sizes talked about in lecture. Do not over-complicate the process.

1. Complete the following IP grid, with the following policy.
    - Access <https://www.its.ohio.edu/randonet> and generate a random **PRIVATE** network number
    - Use a **/22** mask for the random network
    - Use that network for all five interior networks
    - Split the network as follows:
      - SERVERS: 60 hosts + 25% growth (round up)
      - CORP-CLIENTS: 300 hosts + 10% growth (round up)
      - IT-ADMINS: 20 hosts + 10% growth (round up)
      - GUEST-WIFI: 100 hosts + 20% growth (round up)
      - MGMT: 10 hosts + 0% growth
    - Network sizes must be minimized (do not use a /25 if a /26 will do)
    - Allocate the **largest** network first, then work down. All five must fit inside the single /22.
    - DHCP pool sizes for all five networks should be configured for the current number of hosts and growth
    - Follow all other course conventions for gateway selection and DHCP pool locations listed above
    - **HINT:** A /22 holds 1024 addresses. Add up what the five networks need before you start assigning. If your first attempt does not fit, you allocated in the wrong order.

| Name | VLAN | Interface | Address/Mask |
|----------------|------|---------------|------------------|
|ISP Network     |      |               | 132.235.160.0/24 |
|RandoNet /22    |      |               |                  |
|SERVERS Network     |10||
|CORP-CLIENTS Network|20||
|IT-ADMINS Network   |30||
|GUEST-WIFI Network  |40||
|MGMT Network        |99||
||
|**WAN**
|R1                    |    |eth0     |132.235.160.1/24
|(ISP gateway)         |    |         |132.235.160.254
||
|**SERVERS Network**   |10||
|DHCP Pool Start       |||
|DHCP Pool Stop        |||
|R1 (SERVERS gateway) |10|eth1.10|
||
|**CORP-CLIENTS Network**  |20||
|DHCP Pool Start       |||
|DHCP Pool Stop        |||
|R1 (CORP-CLIENTS gateway) |20|eth1.20|
||
|**IT-ADMINS Network** |30||
|DHCP Pool Start       |||
|DHCP Pool Stop        |||
|R1 (IT-ADMINS gateway) |30|eth1.30|
||
|**GUEST-WIFI Network**|40||
|DHCP Pool Start       |||
|DHCP Pool Stop        |||
|R1 (GUEST-WIFI gateway) |40|eth1.40|
||
|**MGMT Network**      |99||
|DHCP Pool Start       |||
|DHCP Pool Stop        |||
|R1 (MGMT gateway) |99 (native)|eth1.99|

### Lab Report Questions (Pre-Lab)

> [!IMPORTANT]
> **Lab Question 1 - Part 1 - IP Grid**
>
> Bring your completed draft IP Grid from step 1 to the lab session and show it to the instructor, including the RandoNet /22 you generated, all five network numbers with masks, both DHCP pool boundaries for each network, and the gateway address for each network. Every row must carry its VLAN ID.

## Task 1 - Configure the Switch

Configure SW1 before you touch R1, so you can watch each half of the trunk come to life.

2. Open the **[Part 1 starter project](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACEgVwQTRwGcGAFJAJwAuDAIzYQAd04A5VBkggWbDtxEMKDAGoAZAILTO4wYYXRa0AGwURtawHYSIu5ACs0GABYAdAA4LIgC0jAHsAB2CcYIBzAE8oUAgYeABjJAQwJBNQULT4kAAPKA8LeDjICgsfAF94AC9g4JQoWi87FxFqGpBk4NZBNH4s7pwASzQEQSg4EE4BsAGp+H5e-v5FkAAzEf40CSQcHCgReE4JEcFkgAt15MjmABN1+vYjk4QmyBEu+7QwEeS0CYANqgEaPBQ-MAAfVoyXw+GgGx8j3gghioXkw16KIKRQs1FKUAo1Ds8EuwU4gmQ6GIZB44h6CC2UTyKCQyUwblcHkg9EgHmcPl0kAAoroQF08PgODwKZhBGFxFKOAB5DYbWaTSCgQqQfFeFyE-neACcZvNFvNPngaSuwTWChQYPuOAwVRqoPBIEhUKQyIsAo8GyM6Mxy2Yq3Euo8PkNIDKIhsZIpVLkmAASmIUsEmSMWdqQCMJgMNuzAXk0IJLrQ8j9OMl+CNQoIRjnMAB1fTiSlIFscgtNzAdaBeGguLwiCwtLMgNmcADWmGgLnHy9XK68Na6SHuToQAFVQlBBPxmGh4Gz+yAuS4eXyLABhSB2EQwOwS+CVy5iAt1htNls2wUHxzAnABFBgT1YedIOCBgyHbGcdz3Q9j1Pc9Z3ZTl3FvXlaEgAARE1RQAIVFHwJS6Hs+3TFZy0gEFCy9H0-XuAM7CDCgfmDeA6xbZBAIQTAWhEzcAHoa3gdh8kEAAJRUFGHUdqHHScWmXDwJQAXW3e4MgQAFwSgjDlRwWUTG6cZI3gcIhG0AhVXVTUhi-H8dSgKcDTsegfN8+g4zKE1VJKEBbXJB1Z2dV1KI9JjMB9Cx7hEM11UIVFQ0wU5ziuKMiljI1qHykByUpalMQQmdGWZPJbMEB8c2qgs3O9QF-2bVshIUBUGEzBhXI-EBoFrVrG3aoCQAAMRGV0KDIOYFi6ahhvrUbBMwHgHwoer+CPLpNN-EaAI69bNtIAaXGWtq1oUDaKAAcTPSkBosS7VuOm7NoAWSiFBJndMkwTQfcEGYWZ7llOyHK4NCzy6WrzPODqhma3VqBNI1aBOQH5UVLohoLXVMfjI5SRmbGFFdDY-vgJaCeaI0Ayxn5MEp6mQH29zXHR4nIBApnMXwYJBAVJouguuneaJsop35zBGyiS42ZeiW+Z55LZYUeXFYG98JZEAKoFVzhyZAQXhcaAaKIltGjSNk2zZFyjcCh8zMABYs1hs+1BHs6UcDVDVK2RvJox8LxqCcPy-OOHnrBEcPCqj3zoGmML7UwJ17hdN1-s9eLfihGM0GgfAbE09KMUy+bPdxSAgqNFwVOTUq0wUKaZrm-h5hrqq81ZLCFBvO98JInkTQIz5JNnYJmYhS5kiPbNIgiqIdnGJ284hAvaHwNHqCQag0pANFK4UW4xgmXLIAjqWoFvOMStTGkPq2+1F+6Bq+4LS9sO5PDeQnuPPUE1xAoBnpie489349GXpgfAOAzwbzilvaE9wTRIBsDYE0IZT7DAvpMeAupG4G25A-FMZUToUDOtmXM+ZQA-0HjhYekBdATX5C4VwIpQHgPilAhkER04KBiBwSIEgkFgnztCCwaAkBIDQPgWg74K6YnPlZK+dgZY83vs3J+mJboPUBAQj+tD+5XiHv-DwT4fCvhjNw2e3o+FL0ESAe0aQog51gJvFq0JYwEGSImJAOCVGjDUYQqAJoiplG0cVchrcQC3W+r9fhJjv4D2vEw-+JF3DUCfLQF6F4eFzwXvw2Bms0CPHdFpXARZ5zAi8TgCgewhI2mGn8AERBmLbzhAiJEOJaqYDQFueAhADptLQB0yRvp-SBh4iAfpCgvxblihIimFAoIIEXC00Z-xxmdOhKxdiQZxDzJAP1LoIzQCQh2RMlBUJErJRNKlY53shziK9A06s4hAnbPaXswuPhi6l1oOXOZLyFlDNNq065fz7kpQ2EfE5Q1c7IJAB8pCULfmTJ3nvA+CKwWnIhRc7x0LJmwsefC55QhMBLWRSs1FFBLhDS2Zc34JLbloIwbQLBlKtQEoGkSq5mLblkqeV7KlChNK0veQypazLiVCu8XcmRciFFKNBeKvl5yMW7NJUlOFeKNUXSlSzBlILvksrGTcxVvj8D+JEIEsVvLBn8u1VahKeryUGt5S9SpdQcz0UYnS2ojTchhLfCQqgcYxHXzaGSI4LgiamQ7PoBgYkGBEA9uwIxMDnGhBqUqF2couphAoKzAtfsA6aigCDA4yyvTBrADYK+y4G70HgNGswRNrgwDbaiqGmAdAppsPBEU6ZNCjrICU5xq80Dr2dn7V2CgHYW3nY5QOWoa04DrZgBtZhm0JtbUTDtvbu2dtXYcBQg7pAMDMAwB8Kp0w8C2toIgIppDkCnRFeBiDz2LtNkLR257K2VmrcwWtniUUNroFfAUJCE1HqmCexDib+2Xr0Neug6aSAUF0ART6RBpCTqcRFYRBxghiN-UW-95smhAaciByAm7t0KAbR4KeupvK31cL249XbkPnoHehhgbGGB3X3CKMg2H2xEAmkQT9mBXEIHceWmUVHl20b7RW+jG6wNbog0GigYAzRXxNC2rRPH+PFUs0mtDKazQME+ndT6JAGAAAoBIjHmAASnkwoUIzAdrRUoxZdTKn-badA7Wqpx80AyTqSiwQIbmm12gD4a0PNoAeFRLF3lRA6QMCzRIe084AA6CAlJjgnJ5WgYlMviA2DmQQZARi1HkPrG0owoidVRWgKmxyiwkGCDupL-WEDAa1JzDoo5-DQBEB4S05oCQ8xjK0DwIhLAgSTi4Y1XU1mng2VfKcXHLCk36DJTAKppAigYKkeBaAbsCEbICBg+wcAMC2PMLQ6HOBeDKyQS493BBICiAwIsxsfiQQB+9-gchYAFaFpD+7ZwdhlfOAwZYEOiwMBzHDvNyRamI4K5WIr-B5xeHq415rrX40dbzN1stVRos7n0oZGGaB3RAA)** if you have not already.

3. Double-click **SW1** and open the **Ports** tab. Set the ports as follows, then **Apply**.

| Port | Mode | VLAN | Allowed | Native | Description |
|:---:|:---:|:---:|:---:|:---:|---|
| 1 | trunk | - | `all` | `99` | TRUNK to R1 eth1 |
| 2 | access | 10 | - | - | VLAN 10 SERVERS |
| 3 | access | 20 | - | - | VLAN 20 CORP-CLIENTS |
| 4 | access | 30 | - | - | VLAN 30 IT-ADMINS |
| 5 | access | 40 | - | - | VLAN 40 GUEST-WIFI |
| 6 | access | 99 | - | - | VLAN 99 MGMT |

**Note:** the VLAN column greys out on a trunk port and the Allowed / Native columns grey out on an access port. That is the interface telling you which fields mean anything for the mode you picked. **Allowed** is the list of VLANs the trunk will carry (`all`, or something like `10,20,30`). **Native** is the one VLAN whose frames leave that port with **no tag**; every other VLAN crossing that port is tagged.

## Task 2 - Build the Trunk and the Subinterfaces

4. Double-click **R1** and stay on the **Interfaces** tab. Expand **eth1** and:
    - Tick **Use VLANs**
    - Choose **Trunk (subinterfaces)**
    - Set **Native VLAN** to `99`
    - Set **Allowed VLANs** to `all`

5. Still inside `eth1`, click **+ Add subinterface** five times, then expand each one and configure it. Each row has a **VLAN tag**, a **Description**, an address (**IP / CIDR** plus **Mask (or prefix)**), and a **NIC up/down** control. Set all four on every row.

   ENE names each new subinterface after its tag and pre-fills the tags 10, 20, 30, 40, 50 - so the first four are already right and the fifth needs its tag changed from 50 to **99**. When you commit the new tag the interface renames itself from `eth1.50` to `eth1.99`.

| Subinterface | VLAN tag | Address | Description |
|---|:---:|---|---|
| `eth1.10` | 10 | &lt;SERVERS LAN gateway IP&gt; | SERVERS |
| `eth1.20` | 20 | &lt;CORP-CLIENTS LAN gateway IP&gt; | CORP-CLIENTS |
| `eth1.30` | 30 | &lt;IT-ADMINS LAN gateway IP&gt; | IT-ADMINS |
| `eth1.40` | 40 | &lt;GUEST-WIFI LAN gateway IP&gt; | GUEST-WIFI |
| `eth1.99` | 99 | &lt;MGMT LAN gateway IP&gt; | MGMT (native) |

**Note:** `eth1` itself never gets an IP address. A trunk physical interface is a carrier for tagged frames, not an endpoint. All five gateway addresses live on the subinterfaces.

6. Open the **NAT** tab. Enable NAT and add **one** source rule: source network = your whole `/22`, outbound interface = `eth0`.

7. Open the **Services** tab, expand **DHCPv4 server**, enable it, and add six pools - one per subinterface. The first pool will be for eth1 interface (no VLAN) expand it and uncheck "Serve DHCP on this interface" as it's a trunk and won't be using DHCP. The other pools will be attached to VLAN interfaces (VIFs). Each pool needs the interface, the subnet, the default gateway, the pool start and stop from your IP Grid, and both DNS servers (`132.235.9.75`, `132.235.200.41`). 

8. Press **Apply**. Then expand **Diagnostics** at the bottom of the R1 modal and run:
    ```
    show ip route
    ```

> [!CAUTION]
> **Turning in evidence:** Every LMS answer is text. Paste commands and their output as text, not as a picture of text, and copy capture rows out of the ENE sniffer as text. Screenshots are accepted only where a question asks for one, and never from a phone camera.

> [!IMPORTANT]
> **Lab Question 2 - Tasks 1 and 2 - Router on a Stick**
>
> a. **Screenshot** of the SW1 **Ports** tab showing all six ports with their Mode, VLAN, Allowed and Native values.
>
> b. **Screenshot** of R1's `eth` **Interfaces** summary that shows VLAN tag and network number.
>
> c. Paste the `show ip route` output from R1. It must show a connected route for all five interior networks plus the ISP network.

## Task 3 - Bring Up the VLANs

Confirm that each host lands in the correct network without any host-side configuration.

> [!NOTE]
> In the following steps as you open console windows move them so that the trunk link is viewable. Zoom in on the trunk and and watch the packetballs move across that link. Note how they are labeled when they go into and out of the TRUNK link. Use the time expansion options at the top to slow it down if needed.

9. Double-click each of the five hosts in turn to open its terminal, and run:
    ```
    dhclient
    ip a
    ```
    (If a host already has a lease from before you configured DHCP, use `dhclient -r` first to release it, then `dhclient` again.)

10. From each of the five hosts, ping that host's own default gateway, using the gateway address from your IP Grid.

11. From File-Server (SERVERS), confirm the network reaches the Internet:
    ```
    ping 8.8.8.8
    ```
    ```
    dig example.com
    ```
    ```
    curl http://example.com
    ```
    (The toolbar's **Destinations** button lists every Internet host this project can actually reach. Anything not on that list will not resolve.)

> [!IMPORTANT]
> **Lab Question 3 - Task 3 - Per-VLAN DHCP**
>
> a. Paste the `ip a` output from all five hosts. Each one must show an address inside that VLAN's own DHCP pool.
>
> b. Paste the `ping 8.8.8.8` output from File-Server.

## Task 4 - Prove the Tunnel

Capture traffic on the trunk and watch five networks share one wire.

12. **Right-click the link between R1 `eth1` and SW1 port 1** and choose **Sniff**. A capture window opens with a dotted connector back to that link. Leave it running. Use the `Dock` option to attach it the bottom dock if desired.

13. From PC-Corp in CORP-CLIENTS (VLAN 20), ping to the CORP-CLIENTS gateway four times (check `ping -?` options). In the sniffer's filter box type:
    ```
    vlan == 20
    ```

14. Change the filter to `vlan == 30` and ping the IT-ADMINS gateway from PC-IT. Then try `vlan == 40` and rerun the PC-Corp ping.

15. From PC-Mgmt (VLAN 99, the native VLAN), ping the MGMT gateway with the sniffer set to `icmp`.

16. Before you stop the capture, set the filter back to `vlan == 20`, press **Ctrl+A** then **Ctrl+C**, and paste the rows somewhere you can keep them. Repeat for `vlan == 30`. Then stop the capture and all the different pings.

> [!IMPORTANT]
> **Lab Question 4 - Task 4 - The Tag on the Wire**
>
> Similarly to using Wireshark you can select multiple summary lines for copy/paste. From the Sniffer gather summary data for the four ping cycles the for `vlan == 20` first and then for `vlan == 30`.

## Task 5 - One Cable, Five Broadcast Domains

Now test what VLANs actually separate, and what they do not.

17. On PC-Corp (CORP-CLIENTS), clear and then display the ARP table:
    ```
    ip neigh flush
    ```
    ```
    ping -c 2 <CORP-CLIENTS gateway address>
    ```
    ```
    ping -c 2 <PC-IT's IT-ADMINS address>
    ```
    ```
    ip neigh
    ```
    (`arp -a` prints the same table in net-tools format if you prefer that view.)

18. From PC-Corp, trace the path to PC-IT:
    ```
    traceroute <PC-IT's IT-ADMINS address>
    ```

> [!IMPORTANT]
> **Lab Question 5 - Task 5 - Inter-VLAN Routing**
>
> a. Paste the `traceroute` from PC-Corp to PC-IT as text.
>
> b. Both hosts are plugged into the same switch, so what does the hop count prove about where traffic between two VLANs is forwarded?

<a id="part-1-evidence"></a>
## Part 1 - As-Built

Paste the grid as text, not as a picture of text. Your instructor has to be able to read the addresses.

> [!IMPORTANT]
> **Lab Question 6 - Part 1 - As-Built IP Grid**
>
> Finalize the IP Grid you drafted in the Part 1 pre-lab using the values actually running at the end of the lab, one row per Ethernet adapter. R1 gets its own row for `eth0`, `eth1`, `eth1.10`, `eth1.20`, `eth1.30`, `eth1.40` and `eth1.99`, and every row carries its VLAN ID. Paste it into the LMS quiz.

> [!IMPORTANT]
> **Lab Question 7 - Part 1 - Project URL**
>
> In your finished Part 1 project use **&#9776; -> Share -> Generate URL/State**, click **URL**, then **Copy**, and paste the link into the LMS quiz. It must open the working configuration carrying your own addressing. Paste it on a single line, because a URL broken across two lines will not load.

<a id="part-2"></a>

# Part 2 - Client-to-Site Tunnels: WireGuard Remote Access

### ENE Start Point Open a project named **Tunnels 2 - WireGuard client-to-site**. If you are asked, choose *Open in a new project*.<br>
**[WireguardVPN - Part 2 project in ENE](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACEgVwQTRwGcGAFJAJwAuDaNhAB3TgDlUGSCBZsO3aAwoMA6gEt+aAOLMBAEwYBjHFrQJBFQQHsKnLYIzxBnTNFrQAbBQCMtBS01CT+ACww-pDUAKwAdLEAnADsAFpi9gAOdjh2AOYAnlCgEDDwpkgIYEgekKBZVSUgAB5QAdDh8MWQ4T4AvvAAXnZ2KFC08QAcvuGDIKZ2rC78daDmltZQcCCcaPxg+9vw-EsrxyAAZjpo4kg4OFD+8JzizqYAFk8VecxGFyN2N9dghxpB-PMjGgwFpTGg6gBtUBaf7yKFgAD64TQsUuplM+H+bkKWTkC1+RNa2x81G6UGoU3gHzsnEEyHQmAAEmM0BQiGQeGJFghrvlmlpOFkiKirqdrJZ+BRDvwtICxCgkKZMLFoJBYpF6JAAIK0cG6lJTMRQ1laZCCLR2BCI0DsskAeQ+DoYAFUEFplU5BIUGAARKRkfxiLRZTD+ajQeI0BJJeIpWJiPYHWHwqAIkBGJ0gAC6gxdskwHq9vv9+0DwbDZFE8Gjsfjibiifo8XCkZe+xhcMR+cLJdgZY58nyo3yODQ8UW42bMfkU2ma8tfazg9zIA+gkEMfgBY8L04X1H47Jx-iU4Ks6jy5Aq9X4W7Gf72aHe4PVsLp-PpaIOW8jmEsRiXHgujzmMD6xvE-jwfB75bjmkB5t+h7DieuxnsWgGupgaAtKgWSztBi4gC28hJNQ8FTK+0D+D48TUOEyEDqh6H7phx4ZrhJajiAeD4BwPAspgcLWEcgEopg6JYrQKRIEgSTQEkmQkmSoF-GIbSQFMBl0jEjK7iybLASAbqXNccJ8gKQqOqK4qStKmCSmgpiCPwzAURqWryDqeoGqa-gAMKQKFpqhUaVrwvadoOoWaGXhWnp2D6foBs49bhr2lGPnGCZJvEKZpuxn47rxF5AROllpRlNarNlobhk2+WtkVHZeJMPblduaFYXhY41WSt4znOC6wSu67TH1nG7txv7YZw-H4RZ15jfeS6YM+3ZvpuHFfotR5-jhAHDQRIEUhBAgTTB23yAhT1IQdFUDRhS18edKXyERJFkZND0gDRdEMUxLFsa9-VcT+J3LatgnCaJ4kgVY5wyTK8mpPglzhEgKQpBppKYKczDnPAenQFMsRGYxtBMmZl0gNy6AUAASmcRwVI5WhivUlFSfwlyaqhoBoIIHy0M01qmCqWT2o6mAaEaUgMAAFAAYnK9r7AAlBmghIPa-nIo+KSvuEkw0EV6q1AA1p4sQJNATuJq7UvzEgRgoLa3rLl5zBoPAfnarq+qQIaRrRKFACi4IhiA8zix8kb8zLcsKwgXI8gwAAyKtiF7PsIH7UAB0HIAhwFYfBcaGvgpEABC6b9PMrJG7CHNk5xyKY9CGLY7j+MpBQUKXLFNoJYr8iTLP8S0AA9FL8DsC0gjcmbFtW22kb9EWK9G80VgELOqLl638BezUCBwmf3kV0jOBiXUCxo9Jw2yWi-c+KkRj+LEaBl4gCDMTK6mxBC6W2NTIy4QUj01MqyJmuckDyzsJhYUTl+ZVxAIFcOhp-BTEgCkOOGsE7czyPwTA+AcCB0ThjOS-c0BJB8PgFI+AfA+CJmSUm5MqSQCSIEWmgiEHmVqpyAAihQPQRtbhIGKNzEUvNxSC2Fv1MWEspZp3hLLaMmclYq3VmQUknlvIoH1i8Q2xtxSPk6CVBIOpEy204A7eQLtnauzcfPROl9va+39vfYOmpQ5BQjqaJIRpwQROoDFJOEtU6gHTroxKXJxF5wLj44updIDl0Cf5HBNdQngnChrU0jdLQX12JYzunNnSUT7piJhLC2EcNHmgceR44q2g7tPEAc9Z5LzEKvdeaDPCviSPYhMu995AQgfzY+1C0B30DhUq+VRb5lwCUJAgyMX6SXRh-epGIUg+FMLA8ISQgEgLJJmZUkD+FeBgT4eBzJEEWQkRQMg-YuYLB5nzUA2DcG1xpMaFIvROHkLsJQycugrB0OmRYBAdtamfyEhQUwpIKASkwkgaW0JsyuS-piQeeMCZiByEIQiGjvEgEIFojiBL8z92xLifEhIyWQtmSAQBdCDmYBwBQPAqDsW4vpYcn+KQ-4AKAeSzl3L5i0oSXiuEDKsZsKHqS+AMrKUpx5b3PlFAPgAEdMWSkLiK-FhzGmsPYeCkAWrfpUvlea5VhzLZKRUmpdlFLfoe3ofIflnADhmrpRahhmJjmnPNhcr1sqPbwAVYy0VYaMRWuaba+1XK4lwuGI6HudTMBDAoOwCBFNtj0CMvA8QUALnPO2C7XA2zHjyBIB8NADAsjMGobCBgRBBbFrUAwZY3lWSLMHQgKE-A8DyJ+RQzA+R+ByLEI-Z+mBsgCraSWrZIkcBWUuHsWZCBmAPD9SAQtzIOSlpgOWkAPRoBpngFWmA97dz0nrVujgmAjQWDhAwI2DBz2uBnZCqhNDAPLpRjSuw+57rvp3dZfdUBD3Ht5fIM9hq7kzBpje7Yz7H13qw18GIb7H4pIYHYay2Y0lSAcrO6FaBYUNu3Su+Q+AoP2Aoo-XdCHIBIZwHvNwRF3C5j1fIGwWQ2p6XCD2IyEQkgCbXpgUKFg0a2AcIGNtAA1HgUhIAMAlm25BQqGDOD2DgS4DBvJOj062vTrB2A4AYJwcjgg7hQQADoIE5GgL2FArAmA7V20wv6jBGF0CtXTtjxmJBtvAS4jpBBkFVHIf+l8LD5Czv6jdZLbQkDsAWot4tssIC44V-mlMezdh8JbJINXau1Z2D0CIq4UgENbtM1ZN9FkbOWf0IAA)**<br>
*Tip: **Ctrl+click** (**Cmd+click** on a Mac) or middle-click the link so it opens in a new tab and these instructions stay put.*

## Part 2 Situation

**Alice is working from home and needs a file off the server at HQ.** Her laptop sits on her own home network behind her own NAT router on Frontier. The server sits on the office LAN behind HQ-Gateway on Spectrum. Neither ISP has any reason to carry traffic addressed to the office's private `<HQ LAN>`, and would drop it if it tried.

This is simialar to Part 1: **wrap the real packet in an outer packet the underlay is willing to deliver.** The outer packet is addressed from Alice's public address to the office's public address. Two perfectly ordinary UDP datagrams as far as Frontier and Spectrum are concerned. Inside is her real packet to `<HQ-Server>`. Because the underlay is hostile this time, the inside is encrypted.

Another change is **who runs the tunnel software**. In a client-to-site (also called remote-access) VPN, the tunnel does not terminate on Alice's home router, her home router knows nothing about the VPN and does not need to. The tunnel terminates on **the laptop itself**. That is why she can take it to a hotel and it still works.

One consequence you will measure in Task 11: once the tunnel is up, Alice's laptop has to decide **which** of its traffic goes through it. Only the office traffic? Or everything, including her personal browsing? That setting is called **split tunnel**, and it is the single most argued-over choice in remote-access VPN design.

## What the Starter Project Already Contains

![Part 2 starting topology](./images/tunnels-part2.png)

Six devices. The public side is already built: both routers are on the Internet, and the two ends are completely unable to reach each other. The private side is blank - no LAN addresses on the routers, no addresses on the Laptop or HQ-Server, and no NAT rules - because you design that addressing in the pre-lab and enter it in Task 6. Each host cables straight into its router's LAN port - there is no switch on either side, because with one host per LAN there is nothing to switch. Nothing about the VPN is configured either. That is your job.

| Device | Configuration |
|---|---|
| **Home-ISP** (cloud) | Frontier/Verizon, `74.40.232.0/24`, gateway `74.40.232.1` |
| **Home-Router** | `eth0` = `74.40.232.2/24` (public), `eth1` not addressed yet; default route via `74.40.232.1`; NAT turned on, no rules yet |
| **Laptop** | not addressed yet - this is Alice |
| **Office-ISP** (cloud) | Spectrum, `24.95.52.0/24`, gateway `24.95.52.1` |
| **HQ-Gateway** | `eth0` = `24.95.52.2/24` (public), `eth1` not addressed yet; default route via `24.95.52.1`; NAT turned on, no rules yet |
| **HQ-Server** | not addressed yet - the server Alice needs |

Two things in that table are worth pausing on:

- The dashed line between the two clouds is ENE's **Internet backbone**. Two different ISPs are genuinely joined; traffic really does cross from one to the other.
- The NAT rule you add to HQ-Gateway in Task 6 has to cover `<VPN client pool>` as well as `<HQ LAN>`. The pool is a network that does not exist anywhere on the canvas yet: it is the address pool the VPN head-end is going to hand out to dialed-in clients. Covering it lets a **full-tunnel** client (Task 11) still reach the Internet through the office. You will come back to it.

### Credentials for this part

Real WireGuard keys are 44-character base64 blobs. ENE uses readable stand-in tokens so you can see at a glance whether two ends match. Use exactly these:

| Thing | Value |
|---|---|
| Head-end public key | `HQ-PUBKEY` |
| Alice's public key | `ALICE-PUBKEY` |
| Username | `alice` |
| Client address pool | from your IP Grid (Lab Question 8) |
| Listen port | `51820` |

<a id="part-2-pre-lab"></a>
## Part 2 - Design (Pre-Lab)

The starter project ships with only the public side configured. **Every private address is yours to design**, and you enter it in Task 6. The public side stays as shipped - Frontier owns `74.40.232.0/24` and Spectrum owns `24.95.52.0/24`, and you cannot invent public space.

Two organizations means two address plans, so generate **two** networks.

19. Go to <https://www.its.ohio.edu/randonet> and generate two random **PRIVATE** network numbers.
    - **Office block** - use a **/24**. Split it into two subnets:
      - HQ LAN: 50 hosts + 20% growth (round up)
      - VPN client pool: 40 teleworkers + 25% growth (round up)
      - Allocate the larger first. Place the two subnets **adjacent** to each other - the single summary NAT rule in Task 6 depends on it.
    - **Home block** - use Randonet to create a second private **/28** for the home LAN. 10 hosts, no growth.
    - Course conventions A-D still apply: gateway at the last usable address, other statics from the low end, sizes minimized.

| Name | Network / Mask | First usable | Last usable | Gateway | Notes |
|---|---|---|---|---|---|
| HQ-Gateway `eth0` | 24.95.52.2/24 | | | 24.95.52.1 | given - Spectrum |
| Office block (RandoNet /24) | | | | | parent of the two below |
| HQ LAN | | | | | HQ-Gateway `eth1` - sized for the whole office, not just the one server |
| VPN client pool | | | | n/a | handed out by the head-end |
| Home-Router `eth0` | 74.40.232.2/24 | | | 74.40.232.1 | given - Frontier |
| Home block (RandoNet /28) | | | | | Home-Router `eth1` |
| Home-Router `eth1`| | | | | static |
| Alice Laptop | | | | | static |

### Lab Report Questions (Pre-Lab)

> [!IMPORTANT]
> **Lab Question 8 - Part 2 - IP Grid**
>
> Bring your completed Part 2 IP Grid to the lab session and show it to the instructor, including both RandoNet networks, the HQ LAN and VPN client pool with masks, the home LAN, and every host address.

## Task 6 - Configure the Project

Apply the plan you just built. Nothing else in Part 2 will work until you do.

#### Home Config
20. On **Home-Router**, set `eth1` to your home-LAN gateway address and mask.
21. On **Home-Router**, add a **single** NAT rule whose source network is the summary CIDR covering the Home LAN, out `eth0`.
22. On the **Laptop**, set its static address, mask, and gateway from your grid.

#### HQ Config
22. On **HQ-Gateway**, set `eth1` to your HQ LAN gateway address and mask.
23. On **HQ-Server**, set its static address, mask and gateway.
24. On **HQ-Gateway**, add a **single** NAT rule whose source network is the summary CIDR covering both your HQ LAN and your VPN client pool, out `eth0`.

## Task 7 - Baseline: Prove You Need the Tunnel

Before you configure anything, document what the network does today. Re-read [the simulator note](#one-thing-about-the-simulator-you-must-understand-before-part-2) first. Look for *where the packet goes*, not at whether ping prints a reply.

25. From the **Laptop** ping its own gateway, and from **HQ-Server** ping its own gateway, to confirm both LANs still work before starting work on the VPN.

26. On the **Laptop**, open the terminal and run each of these, watching the canvas each time:
    ```
    ip a
    ip route
    ping 8.8.8.8
    ping <HQ-Server>
    traceroute <HQ-Server>
    ```

27. On **HQ-Server**, run:
    ```
    ping <first address in your VPN client pool>
    ```

> [!IMPORTANT]
> **Lab Question 9 - Task 7 - Baseline**
>
> a. Paste the `traceroute <HQ-Server>` output from step 26.
>
> b. Watching the ENE Network Map, which device did that packet actually stop at?

## Task 8 - Build the Head-End

The head-end is the always-on server side. It listens; it never calls out.

28. Double-click **HQ-Gateway** and open the **Tunnels** tab. Under **VPN**, click **+ Add VPN tunnel**. A new tunnel opens as **Site-to-Site**, so set **Mode** first - the head-end fields (Client address pool, Networks to push, Max clients, Users) only appear once you choose **Remote Access head-end**. Then configure it:

| Field | Value |
|---|---|
| Tunnel enabled | ticked |
| Name | ```teleworkers``` |
| Type | **WireGuard** |
| Mode | **Remote Access head-end (accepts VPN clients)** |
| Underlay interface | `eth0` |
| Listen port | ```51820``` |
| Local public key | ```HQ-PUBKEY``` |
| Keepalive (s) | ```25``` |
| Client address pool | `<your pool range>` |
| Networks to push | `<HQ LAN>` |
| Max clients | ```1``` |
| Users | click **+ Add user**, then username ```alice```, password ```ALICE-PUBKEY``` |

> [!NOTE]
> VPN Passwords are CASE sensitive!  

Notice what the form does when you pick **Remote Access head-end**: the **Peer endpoint**, **Remote subnets** and **Peer public key** fields disappear. A head-end has no single peer to point at. It does not know who will connect in or from what address. A site-to-site tunnel is the opposite: each end names exactly one peer.

29. Press **Apply**, then expand **Diagnostics** and run:
    ```
    show vpn
    show wireguard
    show vpn sessions
    ```

## Task 9 - Build the Client and Connect

30. **Right-click the Laptop** and pick **VPN client** (or double-click the Laptop and type `vpn` in its terminal - both open the same panel). Click **+ Add VPN profile** and configure:

| Field | Value |
|---|---|
| Name | `HQ-VPN` |
| Type | **WireGuard** |
| Server | `24.95.52.2` |
| Username | `alice` |
| My public key | `ALICE-PUBKEY` |
| Server public key | `HQ-PUBKEY` |
| Split tunnel | **ticked** |

> [!NOTE]
> VPN Passwords are CASE sensitive!  

Look at what this form does *not* ask for. There is no subnet, no interface, no listen port. A VPN client supplies credentials and a server address and is **told** its address and its routes by the head-end at connect time. That is the whole client-to-site model in one form.

31. Click **Connect**. The status pill should flip to **Connected** and the status block below should report an interface, an address out of the pool, the head-end's name, and the networks being routed over the tunnel.

32. In the Laptop's terminal, run:
    ```
    vpn status
    ```
    ```
    ip route
    ```
    ```
    ping <HQ-Server>
    ```
    ```
    traceroute <HQ-Server>
    ```

33. On **HQ-Gateway**, run in Diagnostics:
    ```
    clear
    ```
    ```
    show vpn sessions
    ```
    ```
    show wireguard
    ```

34. On **HQ-Server**, run:
    ```
    ping <assigned VPN address>
    ```

> [!IMPORTANT]
> **Lab Question 10 - Tasks 8 and 9 - The Tunnel Comes Up**
>
> a. **Screenshot** of the HQ-Gateway **Tunnels** tab showing the configured head-end, including the client address pool and pushed networks from your IP Grid.
>
> b. **Screenshot** of the Laptop's **VPN Client** panel showing the status pill reading **Connected**, the assigned address, and the routed networks.
>
> c. Paste the `vpn status` and `ip route` output from the Laptop while connected.
>
> d. Paste the `show vpn sessions` output from HQ-Gateway. It must show your session with its username and assigned address.
>
> e. Paste the `ping` and `traceroute` output from the Laptop to HQ-Server, and the `ping` output from HQ-Server back to the Laptop's assigned VPN address.

## Task 10 - Look Inside the Tunnel

35. **Right-click the link between Home-Router `eth0` and Home-ISP** and choose **Sniff**. This is the untrusted leg - the part of the path that belongs to Frontier. Set the filter to:
    ```
    udp.port == 51820
    ```

36. **Right-click the link between HQ-Gateway `eth1` and HQ-Server** and choose **Sniff** as well. This is the cleartext office LAN, on the far side of where the tunnel is unwrapped. Set that filter to:
    ```
    icmp
    ```

37. With both captures running, ping HQ-Server from the Laptop a few times. Watch the packet ball on the canvas - on the encrypted legs it carries a colored outline ring, and the ring drops once the packet is decapsulated at the head-end.

38. Back on HQ-Gateway's Tunnels tab, expand the tunnel's **Commands (server & client)** panel.

> [!IMPORTANT]
> **Lab Question 11 - Task 10 - Outer Header vs Inner Payload**
>
> a. Ctrl+click one row in each of your two captures for the same ping, copy each, and paste both as text with their header lines. The rows must come from the Home-Router-to-Home-ISP link filtered `udp.port == 51820` and from the HQ LAN link filtered `icmp`.
>
> b. What source and destination address does Frontier see on that packet?

## Task 11 - Split Tunnel vs Full Tunnel

A connected client has to decide which of its traffic goes through the tunnel. That decision is the **split tunnel** checkbox, and it is the most consequential setting in remote-access VPN design.

**Split tunnel on** means the client routes only the networks the head-end pushed - here, the HQ LAN - over the tunnel. Everything else, including Alice streaming video, leaves her home router the ordinary way. The tunnel carries office traffic and nothing else.

**Split tunnel off** - a *full tunnel* - moves the client's default route onto the VPN. Every packet the laptop sends, office or not, is encrypted, shipped to HQ, and let out through the office's Internet connection.

Neither is simply better, and the arguments run in different directions:

| | Split tunnel | Full tunnel |
|---|---|---|
| Office traffic | over the VPN | over the VPN |
| Alice's personal traffic | straight out her home ISP | across the country to HQ and back |
| What HQ can inspect and filter | office traffic only | everything Alice does |
| Load on the HQ Internet link | low | every remote worker's full browsing |
| If Alice's home network is hostile | her other traffic is exposed to it | nothing leaks to it |
| Latency on a video call | direct | HQ becomes a detour |

The security argument for full tunnel is that a laptop on an untrusted home or hotel network should not be talking to the Internet without corporate filtering in the path. The performance argument for split tunnel is that hairpinning every remote worker's Netflix through the office is a lot to pay for that. Most organizations pick one and argue about it forever.

You are about to measure both.

39. With the tunnel connected and split tunnel **on**, run on the Laptop:
    ```
    ip route
    ```
    ```
    traceroute 8.8.8.8
    ```
    ```
    traceroute <HQ-Server>
    ```

40. Open the VPN client panel again and **untick Split tunnel**. Re-run all three commands from step 39 and watch the canvas for the `8.8.8.8` trace. Notice where the outline ring drops off the packet, and which ISP the packet leaves through.

    Then compare the first hop of your two `8.8.8.8` traces. A traceroute only hears from routers that handle the packet *inside* the tunnel. A router that only ever carries the encrypted outer packet never answers, even though the packet crosses it, so it does not appear in the trace. Count the devices a packet visits on the canvas, not in the trace output.

41. Still in full-tunnel mode, go to **HQ-Gateway -> NAT** and **change the rule's source network from your summary CIDR to just `<HQ LAN>`**, so it no longer covers `<VPN client pool>`. Apply. From the Laptop:
    ```
    ping 8.8.8.8
    ```
    ```
    ping <HQ-Server>
    ```
    Read the error message carefully - it names the address that had nowhere to go.

42. Put the summary CIDR back as the rule's source network, then turn split tunnel back **on** before continuing. Confirm the Laptop can reach both `8.8.8.8` and `<HQ-Server>` again.

> [!IMPORTANT]
> **Lab Question 12 - Task 11 - Split vs Full Tunnel**
>
> a. Paste both `traceroute 8.8.8.8` runs, split tunnel on and then off.
>
> b. Name the devices the packet visits with split tunnel **off** that it did not visit with split tunnel **on**.

<a id="part-2-evidence"></a>
## Part 2 - As-Built

Paste the grid as text, not as a picture of text. Your instructor has to be able to read the addresses.

> [!IMPORTANT]
> **Lab Question 13 - Part 2 - As-Built IP Grid**
>
> Finalize the IP Grid you drafted in the Part 2 pre-lab using the values actually running at the end of the lab, and add a row for the address the head-end assigned the Laptop. Paste it into the LMS quiz.

> [!IMPORTANT]
> **Lab Question 14 - Part 2 - Project URL**
>
> In your finished Part 2 project use **&#9776; -> Share -> Generate URL/State**, click **URL**, then **Copy**, and paste the link into the LMS quiz. It must open the working configuration carrying your own addressing. Paste it on a single line, because a URL broken across two lines will not load.
