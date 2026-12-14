# Static Routing

## Goals
- Design and configure a network with static routing
- Watch a router choose a route, and see what happens when the route it needs does not exist
- Provide answers for all **Lab Report Questions** into the LMS

## Resources
- **ENE (ECT Network Emulator)** - https://www.its.ohio.edu/ene
- ENE in-app help: **☰ → Help** for the quick reference, **☰ → More ▸ → Docs** for the full guide
- Configuration examples from previous labs
- [ECT Tech Nugget - N3.0 - Routing Part 1](https://youtu.be/nx7PfG7_Fks?si=TJaXZ8N1cDskJd42)
- [ECT Tech Nugget - N3.1 - Routing Part 2](https://youtu.be/gVAEopOYGa0?si=hw8cvajQPyNvZ_SK)
- Draw.io source for the diagram below - [ene-routing-topology.drawio](./images/ene-routing-topology.drawio)

## Network Diagram

![](./images/ene-routing-topology.png)

## Working in ENE
Read this before starting. ENE runs entirely in the browser, so a few habits keep work from being lost.

- ENE autosaves the active project into the browser it is running in. Use the **same browser on the same machine** for the whole lab, and do not clear site data.
- Devices drag onto the canvas from the **Templates** panel on the left. Wire two devices by clicking a port dot on one device and then clicking a port dot on the other.
- **Double-click a router** to open its configuration modal. **Double-click a client** to open its Linux-style shell.
- The router modal's tabs (Interfaces, Services, NAT, Routing, Tables) run across the top; the **Diagnostics** console is the collapsible section along the bottom. Every change made in a device modal only takes effect after **Apply**.
- Back the work up regularly: **☰ → Generate URL/State → State Code**, then paste the code into the lab notebook.

## Pre-Lab - ENE Starting Point
Start from the project below. It arrives with the devices placed, named, and wired, **Advanced** mode already on, and **nothing configured**.

1. Open the starter: **[ENE Starting Point - ITS-2300-LAB-Static-Routing](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBlAFyRIEsBjAAgCUB7AV0oQHNsQB3AZwDlUGSCACSAFSIBaaAGYADHMkAZAIIAhSaXLVJjFhXacSPTNDnQAbJLkAOaxbELIAFgDskAKyuAdDICcAIwAWkYMAA4MOAxsAJ5QoBAw8FRICGBIJpDAAL7JzAgkaABOmaBUOBRoBVAy8DzFYMVQAfBFzIVFNfAAZhRFaFxIODjNdVwUJFQAFqMg5cwAJlBwIABeDAhCLSA8CCjNuSALaGDUaJkA2qAUS8LHYAD6Fvho+B6yVEYxYUJzUUxLeAADygzjM8DikAscngUwYPBIyHQmAAwv8FgFOFQNr0OFlsrlrrcjicHh4-K45N05BZul8fpg2iwmsDQeCQJDoM4YSA4Qikb86Ji8ghcfEQAYOt0kFRzuK0CQpnJ4ocFVNMfj4GroCqCYSJcT7g9nDZ8AF5AtCPASN9fkyOpwQS52ZC3Dy+YjBJg6DqRWKshKCsVpbLSiA1crNeHFRqcnrYETMEboH5aX5nH4PPTfuVKtVWZAAjYeZzubD4Z7kcIAAoo4VzHEUPGgFAyzDvTzOSBOaGQAAi0BcyryUU6wjCTCKYRwGAJCYNSdJVHeMg8MlcSGzmFzVRIjqgFmhENBlPL-K9NZRvoboqb4tbn2EHY8XaccgAYpBXJ+1H2sZEGDHEAJynGcQAJABdXADAAa0uRNhCUetNwDe4zhEQ1SWeV4V0+eAIiKPdhDQZVDkIVCTnQzDHnJSlqVpTgCKI6MlXA-UbkwJRrxQ0A0NlDDFxoikqRpOl8MA5i1UxMjxT4tABLuUkUzTDMs3EwjMBItj5w4xCZE4HiSVOfjqLJYT6LE4CJM0xUdRkijjPk0yTTNC0rSsjTiMVUj2OJJRnAM2TKJMwTjVNc05EtRjrK89VwPgcjeOCpzQuXWQ1w3aLPPDHyoLWDY5UgC48sKIFjCgYr4CQBZ0gQWVbhIIomDQAkgA)**
2. A **Submission link detected** dialog appears. Choose **Open in a new project**.
3. Confirm the **Project pulldown** reads ``ITS-2300-LAB-Static-Routing`` and the **Advanced** badge is red.

The starter provides:
- ``Cloud1``, ``R1``, ``R2``, ``PC1``, and ``PC2`` on the canvas with the hostnames the IP Grid uses
- Every wire in the Network Diagram, including the ``R1 eth2`` to ``R2 eth0`` transit link across LAN2
- The cloud on the **Ohio University** ISP, still carrying its stock gateway address

The starter deliberately leaves for you:
- Every IP address, mask, default route, DHCP pool, and NAT rule on both routers
- All five router NICs administratively **down**
- The static route this whole lab is about

# Task 1 - Design

## Lab Network Conventions (aka Local Best Practices)
These conventions MUST be used for IP address assignment. These conventions will be in effect for all assignments for the entire semester.
- A. Default Gateway (Router) will use the last usable address in the IP Network
- B. All other static assigned IPs (including other routers that are not the default gateway) start at the beginning of the range
- C. DHCP pools between the statically addressed clients and the Default Gateway
- D. Unless stated otherwise, use the following DNS Name servers: 132.235.132.73, 132.235.132.79

> [!NOTE]
> **Usable** means every address in the network except the network address (all host bits 0) and the broadcast address (all host bits 1). ENE will not put either one on an interface or at either end of a DHCP pool. Two prefix lengths have neither, and ENE accepts every address in them with a warning: a **/31** holds two usable addresses for a point-to-point link between exactly two devices (RFC 3021), and a **/32** is a single-address host route (RFC 4632) with no neighbors on its link.

**HINT:** Think about the "goto" subnet sizes talked about in lecture. Don't overcomplicate the process.

 1. Complete the following IP grid with the following policy.
    - Access https://www.its.ohio.edu/randonet and generate a random **PRIVATE** network number
    - Use a /22 mask for the random network
    - Use that network for interior networks
    - Split the network provided as follows:
    - LAN1 75 Hosts + 25% growth (round up)
    - LAN2 25 Hosts + 50% growth (round up) Administrative network with no DHCP
    - LAN3 150 Hosts + 10% growth (round up)
    - LAN4 50 Hosts + 100% growth (round up)
    - Network sizes must be minimized (i.e., don't use a /25 if a /26 will do)
    - DHCP pool sizes for all LANS should be configured for the current number of hosts and growth
    - Follow all other course conventions for Gateway selection and DHCP Pool locations listed above.
    - **HINT:** Think about the "goto" subnet sizes talked about in lecture. Don't overcomplicate the process.

**Note:** LAN4 is designed but not built. ENE routers carry at most four NICs, and the network diagram shows the three segments this lab deploys. Plan LAN4 anyway, the way a real design leaves room for the next segment.

| Name                  | Interface | Address/Mask         |
|-----------------------|-----------|----------------------|
| **WAN**               |           |                      |
| WAN Gateway (Cloud1)  | e0        | 132.235.205.**G**    |
| R1                    | eth0      | 132.235.205.**X**/25 |
|                       |           |                      |
| **LAN1 Network**      |           |                      |
| DHCP Pool Start       |           |                      |
| PC1 Address           | e0        |                      |
| DHCP Pool Stop        |           |                      |
| R1 (LAN1 Gateway)     | eth1      |                      |
|                       |           |                      |
| **LAN2 Network**      |           |                      |
| R2 (LAN2 Client)      | eth0      |                      |
| R1 (LAN2 Gateway)     | eth2      |                      |
|                       |           |                      |
| **LAN3 Network**      |           |                      |
| DHCP Pool Start       |           |                      |
| PC2 Address           | e0        |                      |
| DHCP Pool Stop        |           |                      |
| R2 (LAN3 Gateway)     | eth1      |                      |
|                       |           |                      |
| **LAN4 Network** (designed, not built) |  |                     |
| DHCP Pool Start       |           |                      |
| DHCP Pool Stop        |           |                      |
| R2 (LAN4 Gateway)     | eth2      |                      |

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 1 - Task 1 - Network IP Grid Report Question:** Into the LMS quiz paste the Pre-Lab IP Grid.

## Network Diagram

2. Create a logical diagram based on the ENE network shown at the top of this lab.

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 2 - Task 1 - Network Diagram Report Question:** Provide exported pre-lab diagram PNG file to the LMS quiz.

3. Based on previous plans, create a **NEW** configuration plan with the addresses selected above that configures both routers' NICs, default routes, and DHCP pools. Use the table below.<br>
    **Important:**
    - R2 will not need NAT. NAT will only be needed on R1.
    - R2's default route will not point to the WAN gateway, **it will** point to the LAN2 gateway.
    - For now, do not add any additional static routes to the plan. Those will be added later.

|Where in ENE | Setting | Planned value
|-----|---------------|------
|Cloud1 → Configure ISP → ISP | Gateway IP / CIDR (cloud's e0) |
|Cloud1 → Configure ISP → ISP | DNS servers (comma list) |
|R1 → Interfaces → eth0 | IP / CIDR |
|R1 → Interfaces → eth1 | IP / CIDR |
|R1 → Interfaces → eth2 | IP / CIDR |
|R1 → Routing → Static Routes | Destination CIDR / Next-hop IP |
|R1 → NAT | NAT outbound traffic on |
|R1 → NAT | Internal networks to NAT |
|R1 → Services → DHCPv4 server, pool on eth1 | Subnet, gateway, DNS, pool start, pool end |
|R2 → Interfaces → eth0 | IP / CIDR |
|R2 → Interfaces → eth1 | IP / CIDR |
|R2 → Routing → Static Routes | Destination CIDR / Next-hop IP |
|R2 → Services → DHCPv4 server, pool on eth1 | Subnet, gateway, DNS, pool start, pool end |

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 3 - Task 2 - Configuration Plan Report Question:** Into the LMS quiz paste the entire plan exactly as you will enter it into ENE for R1 and R2, with real addresses substituted for all of the `<>` placeholders.

# Task 2 - Deploy the Network

4. Open the **ENE Starting Point** from the Pre-Lab if it is not already loaded. The **Project pulldown** should read ``ITS-2300-LAB-Static-Routing``.

5. Apply the plan developed earlier to R1 and R2. Remember that each interface has to be switched **UP** with its NIC toggle, and that every modal needs **Apply**.

6. Double-click PC1 and PC2 to open their shells.

7. Using skills and commands learned from the previous labs, confirm that PC1 and PC2 obtain a DHCP IP with `dhclient` and `show ip`. **Note:** At this point, all devices may not have access to the Internet.

### Pre-Lab Deliverable
- IP Grid
- Network Diagram (with appropriate labels)
- Configuration plans for R1 and R2

![](./images/Pre-Lab-Deliverable.png)

# Task 3 - Network Testing

8. Check connectivity by pinging a reliable IP address from R1 and R2. Use the **Diagnostics** console at the bottom of each router modal.

    ```
    ping 8.8.8.8
    ```

9. Display and capture the route table of R1 and R2 from the same Diagnostics console.

    ```
    show ip route
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 4 - Task 3 - Route Tables Before the Static Route Report Question:** Into the LMS quiz paste the command and every line of output for both routers in step 9. The R1 paste must show the ``R1>`` prompt, its directly connected WAN, LAN1, and LAN2 networks tagged ``C``, and a default route toward the WAN gateway; the R2 paste must show the ``R2>`` prompt, its connected LAN2 and LAN3 networks, and a default route whose next hop is the R1 LAN2 address. Reading the R1 output, which single entry is the one that a packet addressed to a LAN3 host matches at this point in the lab?

10. From the **PC1** shell, ping a reliable IP address. **Note:** At this point, this should work.

    ```
    ping 8.8.8.8 -c 4
    ```

11. From the **PC1** shell, traceroute to PC2's address on LAN3. **Note:** At this point, this should fail. Watch the canvas: the packet leaves R1 on ``eth0`` toward the cloud instead of crossing LAN2 to R2.

    ```
    traceroute <PC2 address>
    ```

12. Start a packet capture on the link between **R1 eth0** and **Cloud1**. Right-click the wire, choose **Sniff**, and set the filter to ``icmp``.

13. Re-run the traceroute from step 11 with the capture open. Note where the ICMP packets go and what address they carry. Use the **Copy** button to keep the rows, labelled as the **PRE**-static route capture. Then close the capture window.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 5 - Task 3 - Pre-Static-Route Packet Path Report Question:** Into the LMS quiz paste the traceroute output from step 11 and the capture rows you kept in step 13, including the source address, destination address, and protocol of the first echo request. Then describe the hop-by-hop path the request is taking. Which router makes the forwarding decision that sends this packet the wrong way, which entry in its route table did the packet match, and why is that the entry it matched?

# Task 4 - Deploy Static Route

14. Add a static route on **R1** that routes traffic for LAN3 via R2's ``eth0`` IP. Open **R1 → Routing → Static Routes**, click **+ Add Route**, and fill in:

    ```
    Destination CIDR: <LAN3 network>/<mask>
    Next-hop IP:      <R2 eth0 IP>
    Description:      LAN3 via R2
    ```

    Click **Apply**.

15. From the **PC1** shell, traceroute to PC2 again. **Note:** At this point, this should work, and the path now crosses R1 and R2 instead of heading for the cloud.

16. From the **PC2** shell, traceroute back to PC1.

17. Start the same capture on the **R1 eth0** to **Cloud1** link, filter ``icmp``, and re-run the traceroute from step 15. Keep the rows as the **POST**-static route capture, then close the capture.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 6 - Task 4 - Post-Static-Route Packet Path Report Question:** Into the LMS quiz paste the traceroute output from steps 15 and 16, and describe the hop-by-hop path the request takes now. On which R1 interface does the traffic to LAN3 leave the router now, and on which interface did it leave in the PRE-static route capture? What did the WAN capture show this time, and why?

18. Display and capture the route table of R1 and R2 again from the Diagnostics console of each.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 7 - Task 4 - Route Tables After the Static Route Report Question:** Into the LMS quiz paste the command and every line of output for both routers in step 18. The R1 paste must now contain an entry whose destination is the LAN3 network and mask and whose next hop is the R2 ``eth0`` address you used in step 14, tagged ``S`` for static rather than ``C`` for connected; the R2 paste must still show only its connected networks and its default route. Why did R2 need no new route entry of its own for this to start working?

## As-Built

### Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 8 - As-Built - IP Grid Report Question:** Finalize the IP Grid you drafted in the pre-lab. Create a table/chart (in Excel or Google Sheets) similar to the Task 1 chart, expanding the IP Grid to show the addresses actually used by each device during the lab. Copy the completed table into the LMS quiz.

> **Lab Question 9 - As-Built - Network Diagram Report Question:** Using information from Draw.IO from lecture/lab/YouTube, finish the network diagram of this project that you started for the pre-lab, so that it documents the network as it was actually built. It will include:
> - Use shapes from ITS scratchpad
> - Place interface names on the diagram in the appropriate places
> - Place IPv4 IPs on the diagram for all objects with the appropriate interface name
> - Add a colored background to denote networks and add network numbers with a mask to the colored squares
> - Inside colored network boxes denote DHCP range(s) used
>
> Export the drawing as a PNG file and upload it to the LMS quiz.

> **Lab Question 10 - As-Built - Configuration Report Question:** The plan you turned in for the pre-lab was the *plan*. This question asks for the **as-built**, meaning the configuration the routers are actually running now that the lab works. Turn in two items: the finalized plan tables for R1 and R2 with every value corrected, including the static route, and the submission URL from **☰ → Generate URL/State → URL** pasted into the LMS quiz as text.
