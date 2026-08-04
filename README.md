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

| Lab | What it covers | Starter project |
| --- | --- | --- |
| [Router Setup and ARP](router-setup-and-arp/) | Router interfaces and host adapters, basic configuration and testing tools, packet capture, and how a host turns an IP address into a MAC address | none yet |
| [IPv4 Subnetting](ipv4-subnetting/) | Splitting a network into LAN segments, client and router addressing, static routes, and NAT masquerade | `ITS-2300-LAB-Subnetting` |
| [DHCP - Client and Server](dhcp-client-and-server/) | Serving a LAN pool from a router, watching DORA and lease renewal in a capture, and reserving addresses by excluding them from the pool | `ITS-2300-LAB-DHCP` |
| [NAT and NMap](nat-and-nmap/) | Source NAT and inbound port forwarding, reading a translation before and after the rewrite, and host and service discovery by hand | `ITS-2300-LAB-NAT-NMAP` |

## Starting points

Three of the labs open with a **Pre-Lab - ENE Starting Point** section carrying
a link that loads a pre-built project: devices placed, named, and wired,
Advanced mode on, and **nothing configured**. Students spend lab time on
addressing and services instead of cabling, and everyone starts from the same
topology, which makes a broken lab far easier to diagnose.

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
- **D.** Unless stated otherwise, use these DNS name servers: 132.235.9.75, 132.235.200.41

## Relationship to the GNS3 write-ups

Each lab has a GNS3 and VyOS counterpart that stays in its own repo. The ENE
version keeps the same IP grids, deliverables, and Lab Report Questions, and
changes only what the platform forces: configuration recipes become
configuration plans, since ENE is configured through its GUI rather than a CLI.

| ENE lab | GNS3 and VyOS original |
| --- | --- |
| [Router Setup and ARP](router-setup-and-arp/) | [ITS-2300-Lab-VyOS-and-ARP](https://github.com/OHIO-ECT/ITS-2300-Lab-VyOS-and-ARP) |
| [IPv4 Subnetting](ipv4-subnetting/) | [ITS-2300-Lab-IP-Subnetting](https://github.com/OHIO-ECT/ITS-2300-Lab-IP-Subnetting) |
| [DHCP - Client and Server](dhcp-client-and-server/) | [ITS-2300-Lab-DHCP](https://github.com/OHIO-ECT/ITS-2300-Lab-DHCP) |
| [NAT and NMap](nat-and-nmap/) | [ITS-2300-Lab-NAT](https://github.com/OHIO-ECT/ITS-2300-Lab-NAT) |

## Editing a diagram

Each `images/` directory keeps the `.drawio` source next to its `.png`. Edit
the source in Draw.io, then re-export with the desktop app's CLI so the PNG in
the write-up matches:

```sh
"C:\Program Files\draw.io\draw.io.exe" --no-sandbox -x -f png --crop -s 2 -b 10 \
  -o images/<name>.png images/<name>.drawio
```

`--crop` trims to the drawing, `-s 2` renders at 2x so the text stays sharp,
and `-b 10` leaves a small border.
