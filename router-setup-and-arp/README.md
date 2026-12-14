# Router Setup and ARP (ENE)

## Goals
- Learn how to configure router interfaces and host network adapters in the ECT Network Emulator (ENE)
- Learn how to use some basic networking configuration and testing tools
- Learn how to use a packet capture tool for network testing within ENE
- Learn how a host turns an IP address into a MAC address on the local segment, and watch that exchange happen
- Provide answers for all **Lab Report Questions** into the LMS

## Toolkit Additions
- ENE, the ECT Network Emulator: <https://www.ohio.edu/ene>

## About ENE

ENE runs entirely in a web browser. There is nothing to install and there is no gHost to boot. Open
<https://www.ohio.edu/ene> and the emulator is ready.

One thing about ENE is worth knowing before you start: **your work is saved in the browser on the machine you
are using.** Switch computers or browsers and your projects do not follow you. Before you close the lab, use
**☰ → Generate URL/State** and save the State Code somewhere you can find it. Pasting that code back into the
same modal rebuilds the whole topology.

## Pre-Lab

- Open <https://www.ohio.edu/ene> and review the built-in reference before you build anything:
    - **☰ → More ▸ → Getting Started** for the one-screen orientation
    - **☰ → Help** for the terminal command list and the save and share options
    - **☰ → More ▸ → Docs** for the full student and faculty reference

#### IMPORTANT - You cannot complete the lab work by reading the reference alone.

### Pre-Lab Drafting Steps
Read through every Task in this lab first, then complete these two drafts **before** building anything in ENE.
Each draft is submitted below as a Pre-Lab Lab Report Question, and each one is finalized again at the end of
the lab.

1. **Draft the IP information table.** Create a table/chart (Excel or Google Sheets) like the blank chart shown
with Lab Question 1 below. Note the addition of the "MAC Address" column. Make one row per network adapter for
every object you will place in this project: Cloud1 (e0), Router-1 (eth0 and eth1), PC-1 (e0), and PC-2 (e0).
Each adapter gets its own row, so a device with TWO adapters gets two rows (like Router-1). Switch1 gets no row
because a switch is transparent at layer 3 and carries no IP address of its own. Fill in every value you can
predict from the lab's recipe (planned addresses, subnet masks, and default gateways) and leave the cells that
cannot be known until the devices are built and running empty.

|Computer Name |Adapter Name | MAC Address | IPv4 Address | Subnet Mask | Default Gateway | IPv6 Address (if available) |
|--|--|--|--|--|--|--|
| | | | | | | |
| | | | | | | |
| | | | | | | |
| | | | | | | |
| | | | | | | |

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 1 - Pre-Lab - IP Grid Question:** Copy the drafted table into the LMS quiz.

2. **Draft the network diagram.** Using information from Draw.IO from lecture/lab/YouTube, plan a network
diagram of this project in Draw.io. The drafted diagram will include:
    - Use shapes *ONLY* from the ITS Scratchpad
    - Make sure the background is set to white
    - Include all relevant interface and IP addressing information that can be planned in advance
The finished topology looks like this. The addresses on the two PCs are the ones the DHCP pool in this lab
hands out first, so your build should match.<br>

![ENE lab topology](./images/ene-topology.png)

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 2 - Pre-Lab - Drawing Diagrams Report Question:** Export the drafted drawing as a PNG file and
> upload it to the LMS quiz.

## Task 1 - ENE Project Setup

3. Open <https://www.ohio.edu/ene>. If the first-run welcome screen appears, read it and close it. Use the
**Project pulldown** on the left of the toolbar to create a **New Project**, then rename it to:
``ITS-2300-Lab-Router-and-ARP``
<br>

4. Find the **Advanced** badge just to the right of the *ECT Network Emulator (ENE)* brand text in the toolbar.
Click it until the tooltip reads **Advanced+v4**. The badge cycles Off, then Advanced+v4, then Advanced+v4/v6.
This lab needs at least Advanced+v4, because the link sniffer and the cloud's ISP settings are hidden until it
is on.
<br>

5. Drag a **Cloud** and a **Router** from the Templates panel on the left onto the canvas. ENE names them
`Cloud1` and `R1` automatically.
<br>

6. Wire the cloud to the router. Click the port dot labeled `e0` on the bottom edge of Cloud1, then click the
port dot labeled `eth0` on Router-1. A line is drawn between them. Every port shows its interface name next to
the dot, so check the labels before you click.
<br>

7. Right-click Router-1 and choose **Rename...**. Name it ``Router-1``. Having a device with a proper name
makes it easier to tell which object you are connected to. This will result in MUCH faster troubleshooting.
Instructors will **OFTEN** ask you to update your object hostname **BEFORE** helping troubleshoot as they won't
know which object is which otherwise.

## Task 2 - Configuring the Router

8. The cloud models the Internet, and by default it does not hand out addresses. Turn its DHCP server on so
Router-1 can lease a public address the way a real edge router does. Double-click **Cloud1** to open the Cloud
modal. On the **ISP** tab, confirm the ISP is set to *Ohio University* (network `132.235.160.0/24`, gateway
`132.235.160.254`, DNS `132.235.132.73` and `132.235.132.79`). Switch to the **Services** tab and check **Enable
DHCPv4 server**, then click **Apply**.
<br>

9. Double-click **Router-1** to open the Router modal. On the **Interfaces** tab, expand `eth0` and set it up as
the WAN side:
    - **Description (optional):** `WAN`
    - **Address mode:** select the **DHCP client** radio button
    - Flip the **NIC** switch so it reads **Up**

    Click **Apply**. Watch the canvas: ENE animates the four DHCP packets, D then O then R then A, between
    Router-1 and Cloud1, and then commits the lease. The collapsed `eth0` summary line now reads
    `DHCP 132.235.160.X/24` with an `UP` pill beside it. A fresh router interface starts administratively down,
    which is why the NIC switch has to be flipped by hand.
<br>

10. Open the **Diagnostics** section at the bottom of the Router modal. This is the router's command line. Run
the following two commands. `ip link` lists every interface with its MAC address, and `show ip route` prints the
routing table, including the default route that the DHCP lease installed.
    ```
    ip link
    show ip route
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 3 - Task 2 - Configuring the Router Report Question:** Provide the output of step 10 to the LMS
> quiz. Paste each command and every line of its output. The paste must show the `eth0` MAC address and a
> default route (`0.0.0.0/0`) pointing at `132.235.160.254`.

## Task 3 - Common Router Diagnostic Commands

11. Stay in the Router-1 **Diagnostics** console. The first troubleshooting step is to ping your own gateway.
The gateway address is the next hop on the `0.0.0.0/0` line from the previous step. Copy it out of that output
and use it here in place of `<gateway>`.
    ```
    ping <gateway>
    ```
<br>

12. The address ``8.8.8.8`` is maintained by Google. This means that it is considered "reliable" and is often
used as a stable representation of access to the broader Internet.
    ```
    ping 8.8.8.8
    ```
<br>

13. `trace` reports every router a packet passes through on its way to a destination. Run it against the same
address so you can compare the two results.
    ```
    trace 8.8.8.8
    ```
<br>

14. Ping and trace both work with a DNS name (aka hostname) similar to a URL in a web browser, but that requires
the domain name service (DNS) to be configured and working. `dig` asks DNS to turn a name into an address.
    ```
    dig google.com
    ping google.com
    ```
    If you want to know what else is reachable from inside the emulator, the **Destinations** button in the
    toolbar lists every host the cloud will answer for.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 4 - Task 3 - Network Diagnostic Tools Report Question:** Provide the output of steps 11, 12,
> 13, and 14 to the LMS quiz. Paste each command and every line of its output. The paste must include the
> packet-loss and round-trip summary lines that each ping prints when it finishes.

## Task 4 - The Router as a Simple Router

15. A router with one configured interface is just an expensive host. Give Router-1 a LAN side. In the Router
modal, on the **Interfaces** tab, expand `eth1` and set:
    - **Description (optional):** `LAN`
    - **Address mode:** select the **Static** radio button
    - **IP / CIDR:** `172.16.85.254`
    - **Mask (or prefix):** `255.255.255.0`
    - Flip the **NIC** switch so it reads **Up**
<br>

16. Hosts on the LAN need addresses. Switch to the **Services** tab, check **Enable DHCP server**, then click
**+ Add DHCP pool** and pick `eth1`. Fill the pool in as follows:

    | Field | Value |
    |--|--|
    | Subnet (CIDR) | `172.16.85.0/24` |
    | Default gateway offered | `172.16.85.254` |
    | DNS server offered | `132.235.132.73` |
    | Secondary DNS (optional) | `132.235.132.79` |
    | Lease duration (seconds) | `86400` |
    | Domain name (optional) | `ene.lab` |
    | Pool start IP | `172.16.85.1` |
    | Pool end IP | `172.16.85.250` |
<br>

17. `172.16.85.0/24` is a private address range. Real ISPs drop packets with a private source address, and ENE
does the same, so the LAN needs network address translation before it can reach the Internet. Switch to the
**NAT** tab and set:
    - Check **Enable NAT (masquerade)**
    - **NAT outbound traffic on:** `eth0`
    - Under *Internal networks to NAT*, click **+ Add internal network** and enter `172.16.85.0/24`

    Click **Apply** to commit the interface, DHCP, and NAT changes together, then close the Router modal.
<br>

18. Drag a **Switch** and a **Client** onto the canvas. Wire Router-1 `eth1` to any port on Switch1, then wire
PC1 `e0` to another port on Switch1. Right-click the client and **Rename...** it to ``PC-1``.
<br>

19. Double-click **PC-1** to open its console. A new client starts with no address at all, so ask the router's
DHCP server for one. Watch the D, O, R, and A packets cross the canvas while the command runs.
    ```
    dhclient
    ```
<br>

20. Use diagnostic commands to confirm what PC-1 actually received, then test the path outward. `ifconfig`
prints the adapter in the familiar Linux format, including the MAC address on the `ether` line.
    ```
    ifconfig
    ip route
    ping 8.8.8.8
    traceroute google.com
    dig google.com
    ```
    **Note:** ENE resolves names forward, from a name to an address. It does not do reverse lookups, so asking
    it to turn an address back into a name returns `NXDOMAIN`.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 5 - Task 4 - The Router as a Simple Router Report Question:** Provide the output of steps 19
> and 20 to the LMS quiz. Paste each command and every line of its output. The paste must show the IPv4 address,
> subnet mask, and default gateway that PC-1 received from the Router-1 DHCP server.

## Task 5 - A Second Host

21. Drag a second **Client** onto the canvas, wire its `e0` to another port on Switch1, and rename it ``PC-2``.
Double-click it to open its console, lease an address, and read the result back. `show ip` is a compact summary
of everything the adapter is currently using.
    ```
    dhclient
    show ip
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 6 - Task 5 - A Second Host Report Question:** Provide the output of step 21 to the LMS quiz.
> Paste each command and every line of its output. The paste must show the address PC-2 received from the
> Router-1 DHCP server and the DNS server it was given.

## Task 6 - ARP

ARP is the protocol used at "layer 2" aka "ethernet layer" aka "switch layer" that devices use to transmit
**FRAMES** on a **LOCAL** level. (Remember Ethernet Frames are Layer 2 and IP packets are Layer 3.)

A host that wants to send to `172.16.85.12` on its own segment already knows the IP address, but the network
card cannot address a frame with an IP. It needs the 48-bit MAC address that goes with it. So the host
**broadcasts** a question, "who has 172.16.85.12, tell me", every station on the segment hears it, the one that
owns the address answers "172.16.85.12 is at 0A:1B:2C:3D:4E:5F", and the answer is cached so the question does
not have to be asked again for every packet.

You are going to see all of that: the broadcast and the reply on the wire, the cache it fills, and what happens
on the second ping once the cache is warm.

22. Open the PC-1 console and look at its ARP cache. `arp -a` prints the cache in the classic net-tools format.
Then empty it so you are watching a resolution from a cold start, and confirm it is empty.
    ```
    arp -a
    ip neigh flush
    arp -a
    ```
    The second `arp -a` reports `(ARP cache empty - nothing resolved yet. Ping a neighbor to populate it.)`
    If the flush reports `(cache was already empty)` that is not an error. A host only ARPs for neighbors on
    its own segment, and nothing you have done so far in this lab has sent traffic to one.
<br>

23. ENE can capture the traffic crossing any link and show it in a Wireshark-style window. Right-click the link
between **PC-1** and **Switch1** and choose **Sniff**. In the sniffer's filter box, cut the display down to the
two protocols of interest:
    ```
    arp || icmp
    ```
    A green border means the filter parsed. A red border means it fell back to plain substring matching, which
    still works here.
<br>

24. With the sniffer open, ping PC-2 from the PC-1 console using the address PC-2 reported in step 21. Traffic
between the two hosts never leaves the segment, so this is exactly the case that needs a MAC address resolved.
    ```
    ping <PC-2 IPv4 address>
    ```
    Watch the canvas before the first echo goes out. The amber request is a **broadcast**, so ENE fires one ball
    at every station in the domain, not just at PC-2. Only the owner answers, and its reply comes back as a
    single unicast ball. In the sniffer those two rows are yellow (ARP) and everything after them is bright pink
    (ICMP).
<br>

25. Immediately read the cache that the exchange just filled.
    ```
    arp -a
    ```
    The `Flags` column reads `C` for a complete entry that was learned dynamically. An entry added by hand with
    `arp -s` would read `CM` for permanent instead.
<br>

26. Now ping PC-2 a second time, while the sniffer is still open.
    ```
    ping <PC-2 IPv4 address>
    ```
    There is no ARP exchange this time. The cache already holds the answer, so the echo requests go straight out.
    This is the entire point of the cache, and it is why a capture that is started too late shows no ARP at all.
<br>

27. The request carried PC-1's own IP and MAC, so PC-2 learned PC-1 at the same moment PC-1 learned PC-2. One
exchange warms both caches. Open the PC-2 console and confirm it.
    ```
    arp -a
    ```
<br>

28. ARP entries do not live forever, because a MAC address behind an IP can change. `ip neigh show` reads the
same cache as `arp -a` in the modern iproute2 format, and unlike `arp -a` it prints the **state** of each entry.
Read it now, while the entry is fresh.
    ```
    ip neigh show
    ```
    The entry reads `REACHABLE`, meaning the host is confident the MAC address is current.
<br>

29. Now wait about a minute without sending anything between the two hosts, then read both views again.
    ```
    ip neigh show
    arp -a
    ```
    The same entry now reads `STALE`. The host still remembers the MAC address, but it is no longer confident
    the mapping is current, so the next packet re-verifies it before relying on it. Note that `arp -a` looks
    **identical** to step 25, because the net-tools view has no column for the state. That is exactly why
    `ip neigh show` is the better tool for this question.
<br>

30. Different device types keep different tables. Right-click each of the three devices below and choose
**Show tables**, then compare what each one holds.
    - **PC-1**: a routing table (the connected route plus the default via the gateway) and its ARP cache, with
      IP / Hostname / MAC / Age / Type columns
    - **Switch1**: no IP routing table at all, only the MAC address table, which records which physical **port**
      each MAC address lives behind
    - **Router-1**: both, with an `Iface` column on its ARP cache so the LAN-side neighbors on `eth1` are
      distinguishable from anything learned on `eth0`

    The host cares about IP to MAC. The switch cares about MAC to port. That difference is the whole reason both
    tables exist.
<br>

31. A router keeps the same kind of cache, and it fills the same way: only for neighbors it has actually talked
to on a directly connected segment. Open the Router-1 **Diagnostics** console and read it before sending
anything.
    ```
    show arp
    ```
    It reports `(ARP cache empty - this router has not resolved a neighbor yet)`. Routing PC-1's traffic out to
    the Internet did not fill it, because the hosts on the LAN are not the destination of that traffic.
<br>

32. Give the router a reason to resolve a neighbor, then read the two tables again.
    ```
    ping 172.16.85.1
    show arp
    show mac address-table
    ```
    `show arp` now lists PC-1 in the classic Cisco layout: Protocol, Address, Age, Hardware Addr, Type,
    Interface. `show mac address-table` reports the **switch's** table rather than one of the router's own,
    which is why the output is labeled `Switch1:`.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 7 - Task 6 - ARP Cache Report Question:** Provide the output of steps 22, 25, 27, 28, and 29 to
> the LMS quiz. Paste each command and every line of its output. The paste must show the empty cache from step
> 22, the populated cache from step 25, PC-2's cache from step 27, and the `REACHABLE` and `STALE` readings from
> steps 28 and 29. Then answer:
> - Why the two pings in steps 24 and 26 behaved differently
> - What `ip neigh show` tells you in step 29 that `arp -a` cannot

> **Lab Question 8 - Task 6 - Packet Capture Report Question:** Use **Copy** in the sniffer toolbar to put the
> capture on the clipboard as tab-separated text and paste every row into the LMS quiz. Then list the following
> values from it:
> - The source and destination IP addresses on the ARP request, and what the destination address signifies
> - The MAC address reported in the ARP reply
> - How many ARP request rows appear for the single resolution in step 24, and why there is more than one

> **Lab Question 9 - Task 6 - Address Tables Report Question:** Provide the tables from steps 30, 31, and 32 to
> the LMS quiz, and then answer the following from them:
> - The MAC address PC-1 has learned for PC-2
> - The switch port PC-2's MAC address is behind
> - Why Router-1's ARP cache was empty in step 31 but not in step 32

## As-Built

> **Lab Question 10 - As-Built - ENE Project Report Question:** Two items for this question.
>
> First, use **☰ → Save PNG** to render the canvas and attach the resulting image (not a photo taken with a
> phone!). The image must show Cloud1, Router-1, Switch1, PC-1, and PC-2, all wired, with the interface labels
> visible on every link.
>
> Second, use **☰ → Generate URL/State**, click **State Code**, and paste the code into the quiz. That single
> line rebuilds your entire topology, so it is also your backup. Save a copy for yourself.

> **Lab Question 11 - As-Built - IP Information Report Question:** Now that every device is built and running,
> update the table drafted in step 1 so every column is filled out as far as the command output allows,
> including the cells that were left empty in the draft. The MAC addresses come from `ifconfig` and `ip link`
> and from the **Show tables** views. Copy the completed table into the LMS quiz.

|Computer Name |Adapter Name | MAC Address | IPv4 Address | Subnet Mask | Default Gateway | IPv6 Address (if available) |
|--|--|--|--|--|--|--|
| | | | | | | |
| | | | | | | |
| | | | | | | |
| | | | | | | |
| | | | | | | |

> **Lab Question 12 - As-Built - Drawing Diagrams Report Question:** Now that the build works, update the
> diagram drafted in step 2 so it carries the real interface and IP addressing information for every device.
> Export the drawing as a PNG file and upload it to the LMS quiz.