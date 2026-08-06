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

ENE draws the Internet as a **cloud**. Any address the cloud does not recognize is treated as "somewhere out on the Internet", and the cloud answers it. That means that **before you build your tunnel, a ping from home to a private address at the office will still print replies.** It has not reached the office. It reached your ISP, and the simulator answered on the Internet's behalf.

So in Part 2, **do not judge reachability by whether ping prints replies.** Judge it by *where the packet went*:

- Watch the animated packet on the canvas. Before the tunnel it flies to the ISP cloud and stops. After the tunnel it walks all the way to the far host.
- Run `traceroute`. Before the tunnel you get a list of your ISP's backbone routers. After the tunnel you get the tunnel.
- Sniff the wire. Before the tunnel there is nothing addressed to the far site on it.

This is not an accident of the simulator being sloppy. It is what a real ISP does with a packet addressed to `192.168.10.10`: RFC 1918 addresses are not routable on the public Internet, so the packet is dropped at the border. ENE is generous enough to reply instead of dropping. The lesson is the same either way, and one of the Lab Report Questions asks you to explain it.

<a id="part-1"></a>

# Part 1 - Layer 2 Tunnels: VLANs and 802.1Q Trunking

### ENE Start Point Open a project named **Tunnels 1 - VLANs**. If you are asked, choose *Open in a new project*.<br>
**[Tunnels - Part 1 project in ENE](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACEgVwQTRwGcGAFJAJwAuDAIzYQAd04A5VBkggWbDtxEMKDAGoAZAILTO4wYYXRa0AGwVaADmsAWEiOiRzkEQHYAdBfsWAWkYA9gAOQThBAOYAnlCgEDDwAMZICGBIJqAhqXEgAB5QfvCxkBQWNgC+8ABeQUEoULReHgCsItRVIElBrIJo-JldOACWaAiCUHAgnP1g-ZPw-D19-AsgAGbD-GgSSDg4UCLwnBLDgkkAFmtJEcwAJmu17IfHCA3unXdoYMNJaCYAbVAwweCi+YAA+rQkvh8NB1jYHvBBNEQvIhj0kflChZqMUoBRqB54BcgpxBMh0MQyDxxN0EJtIrkUEgkpgWi4WvZXLRIPYPJAbLpIABRXQgTp4fAcHhkzCCULiKUcADy63WMwmkFABUguK8LXxfPsXgAnOaLZaLTZ4KlLkFVgoUCC7jgMBUqsDQSBwRCkIjfB57OsjKj0UtmCtxLr7DZDSASiIRLQSWSKXJMAAlMTJIIM4ZM7UgYbjfrrVn-XJoQQXWi5L6cJL8YYhQTDPOYADq+nE5KQbbZRZbmHa0C8NBaXhEFiaOZALM4AGtMNAWpPV+u114650kHdnQgAKohKCCfjMNDwFmDkAcyBcnl6gDCkA8IhgHgl8GrFzERYbTYtm2HYKDY5hTgAigwZ6sIu0FBAwZCdnOe4Hsep7npe86suynLcvQkAACKmqKABCoo2BKnR9gOmbLJWkBAsW3q+v6dyBsGFBfCG8ANm2yDAQgmBNCJ24APR1vA7B5IIAASioKKO47UJO05NKu9gSgAurudzpAgfygjBWHKjgsomF0YxRvAYRCNoBCquqmqDD+f46lAM4Gh49A+b59DxiUpqqRYtoGaSjrzi6bpUZ6zGYL6Fh3CI5rqoQyJhpgJxnJc0aFHGRrUPlICkuSlLokhc70oyuS2YIT55tVRZuT6-yAa27ZCQoCoMNmDCuV+IDQPWrXNu1IEgAAYsMboUGQszzJ01DDY2o2CZgPBPhQ9X8CenSaf+I1AR162baQA0tMtbVrQoG0UAA4he5IDRYl2rcdN2bQAspEKATB6JIgmgh4IMwMx3LKdkOVwGEXp0tXmWcHWDM1urUKaRoptMgPyoqnRDUWuqY4mxJY18mBuusf3wEtBONEavjHNjCgU1TID7e597owmUBgYzZMKPgQSCAqDSdBdtOCkTHmY5wTMgM2kQXKzL0S7z3PuFzsv8-LBZKwNn4SyIAU8zLcuC8L9QDZREto0aata+i5si1RuBQ+ZmB-KWqw2Q6gj2dKOBqhq1bI7kMY2F41CeH5flHOrFBJpHhUx750BTHa4WYM6dyuu6-1evF3wQrGaDQPgyaaelaKZfN3vYpAQVGi0KmpqVGYKFNM1zfwcx11VBbMjhCh3g+BGkdypqEe4knzkE2t3BcSQnrmEQRZE2xjC7BdgkXtD4Gj1BINQaUgCi1cKDcozjLlkBR1L972PGJXplSH1bQ6y9dA1A9FteuEP4+WgU9J56gmuIFAc90QLyXnScIDpMD4BwBeLecUd6QjuKaJAyZkymlDOfIYV8JjwF1M3Y2D8n5pjKidCgZ1cz5kLKAP+w88KPl0BNPkLR7winAZA+Ki9P7dFXpgaIHAIgSBQSCQukILBoCQEgNA+BaCfiruiS+Vkb4eBnE3R+rcX7olug9f4RCv70MHjeEe+FeT2BfDYd8sYeHz34bAoRCgHSpEiHnWA28WqQjjAQJISYkB4NUSMdRxCoCmiKiULkFC26vxALdb6v1YGmN-kPW8LCx4uGoC+WgL0ry8LBE4le8CFDbAeB6LSuASyLkBN4nAFBdhCVtMNH4fwiAsV3jCOECIsS1UwGgHc8BCAHTaWgDpUi-QBn5MGcQ-SFA-h3LFSRzMKAwQQMuFpozfjjM6ZCNiHEeIgHmSAfqnQRmgHBDsiZaCISJWSqaVKczfYjgGqcO4NYPIlIiog1ky5lnegabWcQQTtntL2cXGwpdy60Erscl5CyhkgAuT465EL7kpXWCfE5Q186oJAEClCrS0WTL3gfI+2KEWnKRSiq54LJkYseVi55QhMBLTxSsglFALhDS2Zc74JLbkYKwbQHBLKtTUoGrSgV9LbmMqeT7VlChNIcsBdypafLUWyp8Xc2R8jFHKPhUqyV5ziXaoSklTFlLjUXVVeTblcLQX8rGTcnVfj8ABJEEExVErBlSrNbshllqmXWolS9SpNQ8wMSYpy6ojScjhI-GQqg8ZxG31aCSQ4LRMamS7PoBgYkGBEC9uwYxgjSnHJqUqN2couqhAoCzatAcg6aigCDfYALMBxrAMmG+q4m70HgGmswmMrgwEHQSqGmAdD5uTIhEUmZNALrIM4it680Cb1dgHd2AshbOy3Y5YOWp204E7QobtZg+3ZoHZjYdE6x0joPQcBQM7pAMDMAwJ8KpMw8C2toIgIppDkFXT8pBGAn07uRXuy2T6W3VjbcwDtXj8XdroDffkZDs23smPenDOap0vr0G+ugRaSAUF0IRT6RBpAru+cI0RQRxEQdrVBi2DRYNOXg5AE9Z6QDdvsDPXU3l75YaHXhzN478MB2nURhgAmGB3UPCKMgZHOxEAmkQEDmA3EIA8U2mULGnYwcnc2zjx7EOnuQ7GigYBzQ31NP29WonJDieKq53NhH83mgYJ9O6n0SAMAABQCWGHMAAlFphQIRmA7WisxiyRn2MmcPa27jFmKhVNPmgGSdT8WCHjc0+u0AbA2nVtAewyJssSqIDSBgpaJAOkXAAHQQEpCcU5PK0DEuV8Q6w8yCDIMMao8gja2hGJETqBK0CUzmSWEgQQu0FdmwgODWoObtHHBYZwIh7BWgtHidWsZmj2GcOUFOtAWh2q6ms88Gyb4znvpYEmfQZKYBVNIEUDAUiILQF9gQzZ-gMD2DgBgmw5haCI5wLwLWSAXF+4IJAkQGAlgdtBOHoP+ByFgHVoWaPfunG2C1s4DAlhfGRwgBgeZschF+LUvHdXqwNf4IuLwvX+uDeG1msbBZJuNoy7aPSdo0BGUwh6IAA)**<br>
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

> **Lab Question 1 - Part 1 - IP Grid:** Into the LMS quiz paste your completed draft IP Grid from step 1, including the RandoNet /22 you generated, all five network numbers with masks, both DHCP pool boundaries for each network, and the gateway address for each network. Every row must carry its VLAN ID. Then answer: which of the five networks did you have to allocate first, and why?

## Task 1 - Configure the Switch

Configure SW1 before you touch R1, so you can watch each half of the trunk come to life.

2. Open the **[Part 1 starter project](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACEgVwQTRwGcGAFJAJwAuDAIzYQAd04A5VBkggWbDtxEMKDAGoAZAILTO4wYYXRa0AGwVaADmvUS0EZGrRII6ADpaAVmoAtIwB7AAcgnCCAcwBPKFAIGHgAYyQEMCQTYABfZKDWQTR+TJAknABLNARBKDgQTkKwQpr4fjyC-maQADMy-jQJJBwcKBF4TgkywSSAC07SvIATToAvIPYRsYQUEZyQBbQwMqS0EwBtUDKlhX2wAH1aJPx8aC6bJfhBaJD5Eojmd5AAA8oD56PBYpAACy0eDTIKcQTIdDEMg8cRJNY9SJxXZ4fAcHjwzCCUIgHIXK57A63JBvCyQgDskK6Ri+P1azHa4mBkFBMJAEJENh8sPhiLkmAASmJcggsXEQGUqoUukhjsU0IJprQFftOEl+GUQoIymtMAB1fTiBFIE1JBVGzAiVyeGg+TwiCy0D3iFAZADWmGgPndwdDIe8ZPgSAWKCVAFUQlBBPxmGhdprpmJIKA9QajSazQobOYPQBFBgp1j+ytBBhkc0ykAxuMIRPJ1Pp3Y2u2StonKDnRWUm40umM5kUfYs+B6k3IQsITDelfeAD0Ovg7EBggAEqSFM6vG6PV7XT5IWSALq7GPpBDHK5VtC4AgEokKQ2RabVcnDzCjhYCwiAAnCBXRdIQHxspg4yTDM3IgmCApQNQJaigiSI-A2TYYnKZTYjmIBhEIADCmIEQq2a5ic+bGqaS4KCSDDSgwmZiLs0C6rRhr0UWIAAGJlDgaAUGQDRNLs1DcfqvGLpgPCkRQ5H8EmuyXkReZyQxClKaQUYgD4Ml0fJCiKRQADiaYIgZFjGdp-HmQAspEKC-rs0yXGg8YIMw9QLISQjaG+XAdmmWR-pcAHUpCNhoNA+AiLQl7Qd8sESR08A8klIoobyXoYeKyIKEJIliRl6IUYRoB+vaCg+G4F6QPQkAAEKQpAIEACLuJuIAoEE+wAdMSRJrkEQdAokR9JUZKRSO1K0Pg1AgdQSDUFBICfGlCilBUVSIS4IgMuCIIFSAcKYRKZlKSpY0lFVCq1ZgDW8h1LW0D13WQBYAm+oNPwLCN90YhNmD4DgaZzbAFLRXcCwgUgSVJSBrI7b8+3VFlILQCBp35fyl1FT85n6bK8pEc99WNe9tCQLoAlQj4vIAKL-UN1zA5VYMKNEHARBI0Ow9c1IWGgSBIGg+C0AyaM-HtlRY0CUBMqMeU+OdRNYbplnWUreEUzVaovTTzV05CpGQDYzixezgNc+NQSTSATupJEGARTD-4i3cwoEEkIgiEgcuYArB3Y51fj4xrhNitrN0UC5bmVfh1X9cb1NvWbbVuNQlu0HZ8ADRzewOw9PMgH0SwRVeuBKv6ZzCyAOAUAMS7RtxhzHEQC13A8TwvG84gkdUChoDquyEJpBxHGgPdw2OCz0kyM7EU7o8gJmE-zZgLdVgggYd9PXdz73i-L8yw-r5g7EGVPNEn-PPu3EBoHgZBV9CE6Qve83FDauIYOx9Z5PypHcWK8VErJU-hvced9O4gLPq-MCEFNojyDD-KKCgW5ZkAQg7uZ8lorTWhtGBN8J7wHvmAxBC9kHvzQdfBQ0lPZNxwVxI+D8aHPwRkjWgKMyFjwoSAKhNwuFgJfsBFBH94DoIUJeFhv8cHSQ4dQghtDxaS2lrLGRjDN5CJETPNRz86GoIEYZTBlIcEpWbPg0+C8-b4ADkHMxcDJ62NAYBSR9CzF2RrvAVY7BG6-2WK3VIh1oT8ghLlQWLh0IXRGJCXKeIOAWn0AwNcDAiDKn4OwfW4QnaYBCPXcQyScCEhMFtUIFARJdCVqUgA8hBeoo9fJDB3goEJYAkqHVBNHZCMSzCExqNCV8+JhgKB0GkpK9YWaSk0LMsg3MClTRmu3ZuIVynEiqTUupIVGldGaVAVpOB2kgE6WYQ6lhahRP6TUZCswYAjPWWMzAkzpAMDMAwUi9TJQ8GUtoIgLNpDkCWc7CGUNRnvgqSSEI1S0C1JKXsppmojnMDaV7LBZyKBgDoOEpkfT+QDPucM-kpTXl6HeXQTJJAKC6C6k5Ig0hFmO2dnzIYQRBaQrKR+SpsKdmIrGfsw5kBjmnM6dCQ6FgbAWAJfAIlQzHmkpCuStJ0IGAWXjCzMgNLzREAEkQUFmBXYIHdgKqFWy+Xwt2YK5FLS0UnIxZSTpYFDo2BAjYWVkg7kKugE8slEyKUMDAgwJyFknIkAYAACgXGURoABKQ1CgQjMFUiJM13LoXbKtemoVKKRX2qyLXLaaAdxBMxYIUJayeT0lylE2oBQdwoh4AwXJEgnb+gADoICPK6ag7pPQrjXL68QXQ1iCDIGUZY8gRC5UGARRizds2nIrfvQ+ytIAMmQhCMMHwS0b3qdIFmDAUgQzQMegQhoTgMEGDgBgPRGhaApZwTwXaSDTDPYIJAkQGBKk4F5Ss76738DkLAFtQRhBajPRMPoXbJgMFaPsH9CAGBrFA0UpIDcANntbe2zwI6x0TqnSMWd5RIgLv5YW6MCx7yPjCl2IAA)** if you have not already.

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
| `eth1.10` | 10 | SERVERS gateway | SERVERS |
| `eth1.20` | 20 | CORP-CLIENTS gateway | CORP-CLIENTS |
| `eth1.30` | 30 | IT-ADMINS gateway | IT-ADMINS |
| `eth1.40` | 40 | GUEST-WIFI gateway | GUEST-WIFI |
| `eth1.99` | 99 | MGMT gateway | MGMT (native) |

**Note:** `eth1` itself never gets an IP address. A trunk physical interface is a carrier for tagged frames, not an endpoint. All five gateway addresses live on the subinterfaces.

6. Open the **NAT** tab. Enable NAT and add **one** source rule: source network = your whole `/22`, outbound interface = `eth0`.

7. Open the **Services** tab, expand **DHCPv4 server**, enable it, and add five pools - one per subinterface. Each pool needs the interface, the subnet, the default gateway, the pool start and stop from your IP Grid, and both DNS servers (`132.235.9.75`, `132.235.200.41`).

8. Press **Apply**. Then expand **Diagnostics** at the bottom of the R1 modal and run:
    ```
    show ip route
    ```

> **Lab Question 2 - Task 2 - Router on a Stick:** Paste the `show ip route` output from R1. Then answer: five interior networks now have a gateway address on this router. How many **physical** Ethernet ports are carrying them?

## Task 3 - Bring Up the VLANs

Confirm that each host lands in the correct network without any host-side configuration.

9. Double-click each of the five hosts in turn to open its terminal, and run:
    ```
    dhclient
    ip a
    ```
    (If a host already has a lease from before you configured DHCP, use `dhclient -r` first to release it, then `dhclient` again.)

10. From each of the five hosts, ping that host's own default gateway, using the gateway address from your IP Grid.

11. From File-Server (SERVERS), confirm the network reaches the Internet:
    ```
    ping -c 4 8.8.8.8
    dig example.com
    curl http://example.com
    ```
    (The toolbar's **Destinations** button lists every Internet host this project can actually reach. Anything not on that list will not resolve.)

> **Lab Question 3 - Task 3 - Per-VLAN DHCP:** Paste the `ip a` output from all five hosts. Then answer: every host ran the identical `dhclient` command and none was told which VLAN to use, so what put PC-Guest in the GUEST-WIFI pool?

## Task 4 - Prove the Tunnel

Capture live traffic on the trunk and watch five networks share one wire.

12. **Right-click the link between R1 `eth1` and SW1 port 1** and choose **Sniff**. A capture window opens with a dotted connector back to that link. Leave it running.

13. From PC-Corp (VLAN 20), ping the CORP-CLIENTS gateway four times. In the sniffer's filter box type:
    ```
    vlan == 20
    ```

14. Change the filter to `vlan == 30` and ping the IT-ADMINS gateway from PC-IT. Then try `vlan == 40` while PC-Corp is still pinging.

15. From PC-Mgmt (VLAN 99, the native VLAN), ping the MGMT gateway with the sniffer set to `icmp`.

16. Before you stop the capture, set the filter back to `vlan == 20`, press **Ctrl+A** then **Ctrl+C**, and paste the rows somewhere you can keep them. Repeat for `vlan == 30`. Then stop the capture.

> **Lab Question 4 - Task 4 - The Tag on the Wire:** Paste the copied capture rows for `vlan == 20` and for `vlan == 30` as text, each with its header line. Then answer: all of those frames crossed the same physical cable, so what field in the frame is the sniffer reading to fill in the VLAN column?

## Task 5 - One Cable, Five Broadcast Domains

Now test what VLANs actually separate, and what they do not.

17. On PC-Corp (CORP-CLIENTS), clear and then display the ARP table:
    ```
    ip neigh flush
    ping -c 2 <CORP-CLIENTS gateway address>
    ping -c 2 <PC-IT's IT-ADMINS address>
    ip neigh
    ```
    (`arp -a` prints the same table in net-tools format if you prefer that view.)

18. From PC-Corp, trace the path to PC-IT:
    ```
    traceroute <PC-IT's IT-ADMINS address>
    ```

> **Lab Question 5 - Task 5 - Inter-VLAN Routing:** Paste the traceroute from PC-Corp to PC-IT. Then answer: both hosts are plugged into the same switch, so what does the hop count prove about where traffic between two VLANs is forwarded?

<a id="part-1-evidence"></a>
## Part 1 - As-Built Evidence

Prove it ran. Paste terminal output and capture rows as text, not as a picture of text - your instructor has to be able to read the addresses.

> **Lab Question 6 - Part 1 Evidence - VLANs:** Upload / paste all of the following from your finished Part 1 project.
>
> a. **Screenshot** of the SW1 **Ports** tab showing all six ports with their Mode, VLAN, Allowed and Native values
>
> b. **Screenshot** of R1's **Interfaces** tab with `eth1` and all five subinterfaces expanded far enough to show each VLAN tag and address
>
> c. **CLI paste** of `show ip route` from R1, showing a connected route for all five interior networks plus the ISP network
>
> d. **CLI paste** of `ip a` from all five hosts, each showing an address inside that VLAN's own DHCP pool
>
> e. **CLI paste** of `traceroute` from PC-Corp to PC-IT, and of `ping -c 4 8.8.8.8` from File-Server
>
> f. **Captured rows from Sniffer** copied as text (Ctrl+A, Ctrl+C) from the trunk link for `vlan == 20` and for `vlan == 30`, each with its header line so the VLAN column is visible

> **Lab Question 7 - Part 1 - As-Built IP Grid:** Finalize the IP Grid you drafted in the Part 1 pre-lab using the values actually running at the end of the lab, one row per Ethernet adapter - R1 gets its own row for `eth0`, `eth1`, `eth1.10`, `eth1.20`, `eth1.30`, `eth1.40` and `eth1.99`, and every row carries its VLAN ID. Paste it into the LMS quiz. Then answer: name one value that changed from your pre-lab plan, and why.

> **Lab Question 8 - Part 1 - Project URL:** In your finished Part 1 project use **&#9776; -> Share -> Generate URL/State**, click **URL**, then **Copy**, and paste the link into the LMS quiz. It must open the working configuration carrying your own addressing. Paste it on a single line - a URL broken across two lines will not load.

<a id="part-2"></a>

# Part 2 - Client-to-Site Tunnels: WireGuard Remote Access

### ENE Start Point Open a project named **Tunnels 2 - WireGuard client-to-site**. If you are asked, choose *Open in a new project*.<br>
**[WireguardVPN - Part 2 project in ENE](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACEgVwQTRwGcGAFJAJwAuDaNhAB3TgDlUGSCBZsO3aAwoMA6gEt+aAOLMBAEwYBjHFrQJBFQQHsKnLYIzxBnTNFrQAbBVoAHP4ALCQAjNCQwQCskNTRAHTxtABaYvYADnY4dgDmAJ5QoBAw8KZICGBIHpCgGRVFIAAeUGHUcCCFUQDsAL7wAF52dihQtAk+AdT9IKZ2rC78NaDmltZQHZxo-GDbG-D884v7IABmOmjiSDg4rfCc4s6mABZ3sznMRidD7G+cCKNIGEZkY0GAtKY0DUANqgLRfeSgsAAfWCaGip1MpnwXzc+Qycne81xzQ2Pmo8C61AC8Gedk4gmQ6EwAAkRmgKEQyDwxHMEOdco0tJwMkQEWdDtZLPwKLt+FofmIUEhTJhopFosFIPRIABBWhAyLdAJiUEMrTIQRaOwIGGgJmEgDyz2tDAAqggtHKnIJ8gwACJSMhhMRaDKYNrQBI0RIATgS3WiYi2OwhUKg0JARltIAAuv17bJMM7XR6vdsfX7A2RRPAwxH2tH4tH6AlgiH7ttwZCYVmc-nYIXmfJcsNcjg0Ak5qM6+H5AEEgul8mu2ne89BIJw-Bsx57pxXgOh4TdwlR3kJ6G5yAl222yvUz2MyAN1vTTn94eC4gi-JzMTTjwXQpxGK8IwSMIIIgh9u3TSBM1fbc+z3EBOAPPNvwdTA0CaVAMgnECZxAet5FjagIICYJozCHwkmCGC12fRD3xQtCvwHEA8HwDgeHpTBIWsPZv3hTAkVRWhuiQJBY2gWN0nxQl-0+MQWkgAJ1MpKBqVpelGV-EBHVOc5IU5bleRtAUhRFMVMBFNBTEEfhmCI5VVXkdVIE1bUDTCABhSBfINXzdVNKErUta0c3g49ixdOx3U9b1nCrIMO2I69IybOMEyTTtHzgzNdwwwcf2HAy4oS8slmSgMg1rdKGyjGMW3GdsGKfeDkOKmKRzHAjpzA+dF2Gk08tg9dNyQorP260qT1tM8+tcBqhoXKj6LGxjOuYncP1Q9Cjzm-iPiMQCBEnAbZ3AyCbvagqX0mljkwOzD9JwvD+tAq7SPIsJKOo2jqA21DVw6hDHt21iXo4rieL4v8rGOYTxTE2NunwU5giQbpunkglMEOZhjngVToACaJNJgMJaB0hksPkNl0AoAAlI49jKCytEFWpiME-hThVODQDQQRnloRozVMeUMitG1MA0XUpAYAAKAAxSUrW2ABKZNBCQK03Lha9unW8YaCapVqgAa08aJEmgO3o0d8WZiQIwUAtN050c5g0HgVy1Q1LUdV1MIAoAUSBf0QBmEXnhDHnJel2WEFZdkGAAGUV3X9YhIUMpkiDJgSaIzc1S3OBt+QHftx2a4SF34Ddj2EC9qAfb9kAA-coPvL1VWgS1AAhJNehmBlc9MVmiYKuEUbBZE0YxrGcYoUFTlC80Irl+Rxj3huAHpxfgdgmkENljdNpsoxDXpcxP-XGisAgJwRDuDmYCc7WI+eUSXzHsbdAoJaY+IAnITikM5bi-BWg0xAEcfA8wEBGCIHzAWkJsKi1AZweY-BIRSBFuIOw-Aq4gDCIXGiC5S6H2gMDRyFROB4BTpgZUnAACOvt+BuwwHfMeTcjBVAQJCN+TlO6wxwLxGosxEZCRKiJREC8fBoyMGEaIaBQG+nxn+CwiMVIbHJpTYI3Q4F0jpvpDOSAZZ2CQnySyPNu4gA8l5HUf1IDdEjqraO9w9YG3zhGChxdqHUwrqQ+uYTnZiFyPrS4SAuhkICVQsu9EZhzByDA+Q+AcC+xjsjUSC80Cxh8PgdGPgfB40JITYmpJICxmppTaAdSXy6XpiAFkABFCgeholXEKBzfkXMhRoMFssEAcdxaJyhFLMMzD5AKyVsrMgBIHJORQDrbxk8-HVyorGRI6powhNtrXI5DcY78Jbm3SA78u4qkDp5YOBpYy6iBE86gIVY6iwTqAJO0zIqsjaZnbO6zfE8xIvEm+xdqZO2Bqw0Jdc4WJEbiAZuntvaiP9jcnudy+5+UgKrA0Q8TR8NQj4iE08XDf3kVmfJhTin4FKWvNAG8dxhQtLnHeIB957yPmIU+59rGeG2bsm+Md74-kEE-ZAmS0AiN9h-L+GY555JRAUopJS-AgLEOAtAkCUDQNgfABBSCUFDIwfIMZyZcH4MIcQ0h5DwULkhbQA+tD0hcNtEw358hWEcO2Nw05iqFHKppWq4B+s0pap1XqmAcDDWsGNYsdBhJzX3Etdq61JCIzjAXFyl1bg3WMLZanL11QfVcNBCKolbtBHCPbmiziBA4ZSIEkjORv9kTdB8KYIxwRYwaIUrZLs7NqkyTgV0YIPgTHNP0u0igZBB0wL6XY0ADinH3MgOSPU3QohlKBXnEFBd7UQXGME9FldDlO2OaAqJLgen+MPZCh2ySOZpMwLkXQVgcmiosAgK2FLxQ4AoKYAkFBhRISQBLMEaYbKBsXujABOMxBZCEJgsWpyQCEAmbBaDVKURogxFiHEiHiHirNS7XJ8gAN4CsWBiDWG21KO6CotRoCkMkdGYijDXzIOQmw6jODK9cbwFYyh2+5HOIUGeGwkDIoxDgcw1BttKraWlKI8hs1WC0OcZwwppV4lJLSVkqptj6icmtswABzgOxZO0Z0zBjtXaTa9qM9hDjNmeOKeDXSndIBhPqfjp+wYNpZ4-0wAMYBIs9HRtHWMeA4goC9pMRsB2uAG23HkCQZ4aAGAZGYJkiEDBUGLHYMIdQCwnIMmlQwON2w8C9NmNkYhr6uF1fEZIzAmQKATlOOKlL3EcCGVOFsEjCBP44DE2FukzISYbHoPUxMsWNjzZfFpZL9a+uYF1BYSEDB9YMEm1lhgdqi6JJocDVJjWMlZOWq1+G6G7Cbi+mtjgA2htQBGzccbEm2GRYCKtro0AltxZgEt14cRVviL+QwOwRk0wAqVodhJR7TvmRfSOd9qdeuNswIgh7RFxEvYi5Ad7Y3RUuDPn+9rFAMj1VUsEdslMwg9rcDhNjvkdHWFsA4H0WWABqPApCQAYKLLLFjqMMGcFsHApwGBOVtELzLQvWDsBwAwHB3WrjAQADoIBZGgN2FArAmBy3l0wO2jBGF0GhQXtCEg7JLhbeApwbSCDIAqOQqim4WFyEWzijKes+YtCQOwoXwv+4yBaAnJHQCk3bG2HwwRaCxiT8n5PHQuiM4XN0P6Y9RVVoqDWy5oix5AA)**<br>
*Tip: **Ctrl+click** (**Cmd+click** on a Mac) or middle-click the link so it opens in a new tab and these instructions stay put.*

## Part 2 Situation

Part 1's tunnel rode over a cable you owned, between two devices you controlled, with no encryption, because nothing hostile could get between the two ends.

Now change one thing: the two ends are 200 miles apart and everything between them belongs to somebody else. **Alice is working from home and needs a file off the server at HQ.** Her laptop sits on her own home network behind her own NAT router on Frontier. The server sits on the office LAN behind HQ-Gateway on Spectrum. Neither ISP has any reason to carry traffic addressed to the office's private `<HQ LAN>`, and would drop it if it tried.

The move is exactly the same as Part 1: **wrap the real packet in an outer packet the underlay is willing to deliver.** The outer packet is addressed from Alice's public address to the office's public address. Two perfectly ordinary UDP datagrams as far as Frontier and Spectrum are concerned. Inside is her real packet to `<HQ-Server>`. Because the underlay is hostile this time, the inside is encrypted.

The other thing that changes is **who runs the tunnel software**. In a client-to-site (also called remote-access) VPN, the tunnel does not terminate on Alice's home router - her home router knows nothing about the VPN and does not need to. The tunnel terminates on **the laptop itself**. That is why she can take it to a hotel and it still works.

One consequence you will measure in Task 11: once the tunnel is up, Alice's laptop has to decide **which** of its traffic goes through it. Only the office traffic? Or everything, including her personal browsing? That setting is called **split tunnel**, and it is the single most argued-over choice in remote-access VPN design.

## What the Starter Project Already Contains

![Part 2 starting topology](./images/tunnels-part2.png)

Six devices. Both ends are already on the Internet and completely unable to reach each other. Each host cables straight into its router's LAN port - there is no switch on either side, because with one host per LAN there is nothing to switch. Nothing about the VPN is configured. That is your job.

| Device | Configuration |
|---|---|
| **Home-ISP** (cloud) | Frontier/Verizon, `74.40.232.0/24`, gateway `74.40.232.1` |
| **Home-Router** | `eth0` = `74.40.232.2/24` (public), `eth1` = `<home gateway>/24`; default route via `74.40.232.1`; NAT masquerade for `<home LAN>` |
| **Laptop** | `<Laptop LAN address>/24`, gateway `<home gateway>` - this is Alice |
| **Office-ISP** (cloud) | Spectrum, `24.95.52.0/24`, gateway `24.95.52.1` |
| **HQ-Gateway** | `eth0` = `24.95.52.2/24` (public), `eth1` = `<HQ gateway>/24`; default route via `24.95.52.1`; NAT masquerade for `<HQ LAN>` **and** for `<VPN client pool>` |
| **HQ-Server** | `<HQ-Server>/24`, gateway `<HQ gateway>` - the server Alice needs |

Two things in that table are worth pausing on:

- The dashed line between the two clouds is ENE's **Internet backbone**. Two different ISPs are genuinely joined; traffic really does cross from one to the other.
- HQ-Gateway has a NAT rule for `<VPN client pool>`, a network that does not exist anywhere on the canvas yet. That is the address pool the VPN head-end is going to hand out to dialed-in clients. The rule is there so that a **full-tunnel** client (Task 13) can still reach the Internet through the office. You will come back to it.

### Credentials for this part

Real WireGuard keys are 44-character base64 blobs. ENE uses readable stand-in tokens so you can see at a glance whether two ends match. Use exactly these:

| Thing | Value |
|---|---|
| Head-end public key | `HQ-PUBKEY` |
| Alice's public key | `ALICE-PUBKEY` |
| Username | `alice` |
| Client address pool | from your IP Grid (Lab Question 7) |
| Listen port | `51820` |

<a id="part-2-pre-lab"></a>
## Part 2 - Design (Pre-Lab)

The starter project ships with working addresses so you can see the topology, but **they are not the addresses you will use.** Design your own, then re-address the project to match. The public side stays as shipped - Frontier owns `74.40.232.0/24` and Spectrum owns `24.95.52.0/24`, and you cannot invent public space.

Two organizations means two address plans, so generate **two** networks.

19. Go to <https://www.its.ohio.edu/randonet> and generate two random **PRIVATE** network numbers.
    - **Office block** - use a **/24**. Split it into two subnets:
      - HQ LAN: 50 hosts + 20% growth (round up)
      - VPN client pool: 40 teleworkers + 25% growth (round up)
      - Allocate the larger first. Place the two subnets **adjacent** to each other - Task 9 depends on it.
    - **Home block** - use a **/28** for the home LAN. 10 hosts, no growth.
    - Course conventions A-D still apply: gateway at the last usable address, other statics from the low end, sizes minimized.

| Name | Network / Mask | First usable | Last usable | Gateway | Notes |
|---|---|---|---|---|---|
| Office block (RandoNet /24) | | | | | parent of the two below |
| HQ LAN | | | | | HQ-Gateway `eth1` - sized for the whole office, not just the one server |
| VPN client pool | | | | n/a | handed out by the head-end |
| Home block (RandoNet /28) | | | | | Home-Router `eth1` |
| HQ-Server | | | | | static |
| Laptop (LAN address) | | | | | static |
| HQ-Gateway `eth0` | 24.95.52.2/24 | | | 24.95.52.1 | given - Spectrum |
| Home-Router `eth0` | 74.40.232.2/24 | | | 74.40.232.1 | given - Frontier |

### Lab Report Questions (Pre-Lab)

> **Lab Question 9 - Part 2 - IP Grid:** Into the LMS quiz paste your completed Part 2 IP Grid, including both RandoNet networks, the HQ LAN and VPN client pool with masks, the home LAN, and every host address. Then answer: you placed the HQ LAN and the client pool next to each other inside one /24. Write the single CIDR that covers both.

## Task 6 - Re-address the Starter Project

Apply the plan you just built. Nothing else in Part 2 will match the instructions until you do.

20. On **Home-Router**, set `eth1` to your home-LAN gateway address and mask, and update the NAT rule's source network to your home block.
21. On the **Laptop**, set its static address, mask and gateway from your grid.
22. On **HQ-Gateway**, set `eth1` to your HQ LAN gateway address and mask.
23. On **HQ-Server**, set its static address, mask and gateway.
24. On **HQ-Gateway**, replace the two NAT rules with a **single** rule whose source network is the summary CIDR you worked out in Lab Question 11, out `eth0`.
25. From the Laptop ping its own gateway, and from HQ-Server ping its own gateway, to confirm both LANs still work before you go near the VPN.

## Task 7 - Baseline: Prove You Need the Tunnel

Before you configure anything, document what the network does today. Re-read [the simulator note](#one-thing-about-the-simulator-you-must-understand-before-part-2) first - you are looking at *where the packet goes*, not at whether ping prints a reply.

26. On the **Laptop**, open the terminal and run each of these, watching the canvas each time:
    ```
    ip a
    ip route
    ping -c 4 8.8.8.8
    ping -c 4 <HQ-Server>
    traceroute <HQ-Server>
    ```

27. On **HQ-Server**, run:
    ```
    ping -c 4 <first address in your VPN client pool>
    ```

> **Lab Question 10 - Task 7 - Baseline:** Paste the `traceroute <HQ-Server>` output from step 26. Then answer: watching the canvas, which device did that packet actually stop at?

## Task 8 - Build the Head-End

The head-end is the always-on server side. It listens; it never dials.

28. Double-click **HQ-Gateway** and open the **Tunnels** tab. Under **VPN**, click **+ Add VPN tunnel** and configure it:

| Field | Value |
|---|---|
| Tunnel enabled | ticked |
| Name | `teleworkers` |
| Type | **WireGuard** |
| Mode | **Remote Access head-end (accepts VPN clients)** |
| Underlay interface | `eth0` |
| Listen port | `51820` |
| Local public key | `HQ-PUBKEY` |
| Keepalive (s) | `25` |
| Client address pool | `<your pool range>` |
| Networks to push | `<HQ LAN>` |
| Max clients | `0` |
| Users | one row: username `alice`, secret `ALICE-PUBKEY` |

Notice what the form does when you pick **Remote Access head-end**: the **Peer endpoint** and **Remote subnets** fields disappear. A head-end has no single peer to point at - it does not know who will dial in or from what address. A site-to-site tunnel is the opposite: each end names exactly one peer.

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

Look at what this form does *not* ask for. There is no subnet, no interface, no listen port. A VPN client supplies credentials and a server address and is **told** its address and its routes by the head-end at connect time. That is the whole client-to-site model in one form.

31. Click **Connect**. The status pill should flip to **Connected** and the status block below should report an interface, an address out of the pool, the head-end's name, and the networks being routed over the tunnel.

32. In the Laptop's terminal, run:
    ```
    vpn status
    ip route
    ping -c 4 <HQ-Server>
    traceroute <HQ-Server>
    ```

33. On **HQ-Gateway**, run in Diagnostics:
    ```
    show vpn sessions
    show wireguard
    ```

34. On **HQ-Server**, run:
    ```
    ping -c 4 <assigned VPN address>
    ```

> **Lab Question 11 - Task 9 - The Tunnel Comes Up:** Paste the `vpn status` output from the Laptop. Then answer: what address did the head-end assign the Laptop, and where did that address come from?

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

> **Lab Question 12 - Task 10 - Outer Header vs Inner Payload:** Ctrl+click one row in each of your two captures for the same ping, copy each, and paste both as text with their header lines. Then answer: what source and destination address does Frontier see on that packet?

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
    traceroute 8.8.8.8
    traceroute <HQ-Server>
    ```

40. Open the VPN client panel again and **untick Split tunnel**. Re-run all three commands from step 39 and watch the canvas for the `8.8.8.8` trace.

41. Still in full-tunnel mode, go to **HQ-Gateway -> NAT** and **delete the rule whose source network is `<VPN client pool>`**. Apply. From the Laptop:
    ```
    ping -c 4 8.8.8.8
    ping -c 4 <HQ-Server>
    ```
    Read the error message carefully - it names the address that had nowhere to go.

42. Put the `<VPN client pool>` NAT rule back, then turn split tunnel back **on** before continuing. Confirm the Laptop can reach both `8.8.8.8` and `<HQ-Server>` again.

> **Lab Question 13 - Task 11 - Split vs Full Tunnel:** Paste both `traceroute 8.8.8.8` runs - split tunnel on, then off. Then answer: name the devices the packet visits with split tunnel **off** that it did not visit with split tunnel **on**.

<a id="part-2-evidence"></a>
## Part 2 - As-Built Evidence

Prove it ran. Paste terminal output and capture rows as text, not as a picture of text - your instructor has to be able to read the addresses.

> **Lab Question 14 - Part 2 Evidence - WireGuard Client-to-Site:** Upload / paste all of the following from your finished Part 2 project.
>
> a. **Screenshot** of the HQ-Gateway **Tunnels** tab showing the configured head-end, including the client address pool and pushed networks from your IP Grid
>
> b. **Screenshot** of the Laptop's **VPN Client** panel showing the status pill reading **Connected**, the assigned address, and the routed networks
>
> c. **CLI paste** of `vpn status` and `ip route` from the Laptop while connected
>
> d. **CLI paste** of `show vpn sessions` from HQ-Gateway showing your session with its username and assigned address
>
> e. **CLI paste** of `ping` and `traceroute` from the Laptop to HQ-Server, and of `ping` from HQ-Server back to the Laptop's assigned VPN address
>
> f. **Captured rows from Sniffer** copied as text from the Home-Router-to-Home-ISP link filtered `udp.port == 51820`, next to rows from the HQ LAN link filtered `icmp`

> **Lab Question 15 - Part 2 - As-Built IP Grid:** Finalize the IP Grid you drafted in the Part 2 pre-lab using the values actually running at the end of the lab, and add a row for the address the head-end assigned the Laptop. Paste it into the LMS quiz. Then answer: which address in your grid did you not choose yourself, and what handed it out?

> **Lab Question 16 - Part 2 - Project URL:** In your finished Part 2 project use **&#9776; -> Share -> Generate URL/State**, click **URL**, then **Copy**, and paste the link into the LMS quiz. It must open the working configuration carrying your own addressing. Paste it on a single line - a URL broken across two lines will not load.
