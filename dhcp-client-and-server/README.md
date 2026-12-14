# DHCP - Client and Server

## Goals
- Configure the DHCP server on a router for a LAN subnet
- Use a packet capture to see, display, and learn about DHCP
- Learn to use configuration plans to make labs easier/faster
- Provide answers for all **Lab Report Questions** into the LMS

## PreLab
-   Thursday Pre-Lab Checkpoint. This lab has a checkpoint that students need to be at **BEFORE** the Thursday lab session.
-   Load the **ENE Starting Point** below before the Thursday session so lab time goes to configuration instead of cabling.

## Resources
-   **ENE (ECT Network Emulator)** - https://www.its.ohio.edu/ene
-   ENE in-app help: **☰ → Help** for the quick reference, **☰ → More ▸ → Docs** for the full guide
-   Configuration examples from previous labs
-   Watch the following [ECT Tech Nuggets](https://www.youtube.com/@ecttechnuggets9126/featured) videos on YouTube:
    -   [ECT Tech Nugget - N6.1 - DHCP](https://www.youtube.com/watch?v=ja_n-MZZxD4&list=PLEA5GnkCPRTlvN_eyR99jOSsBCaV6khRS)
-   Draw.io source for the diagram below - [ene-dhcp-topology.drawio](./images/ene-dhcp-topology.drawio)

## Network Diagram

![](./images/ene-dhcp-topology.png)

## Working in ENE
Read this before starting. ENE runs entirely in the browser, so a few habits keep work from being lost.

- ENE autosaves the active project into the browser it is running in. Use the **same browser on the same machine** for the whole lab, and do not clear site data.
- The **Project pulldown** (upper left) creates, renames, and switches projects.
- Devices drag onto the canvas from the **Templates** panel on the left. Wire two devices by clicking a port dot on one device and then clicking a port dot on the other.
- **Double-click a router** to open its configuration modal. **Double-click a client** to open its Linux-style shell.
- The router modal's tabs (Interfaces, Services, NAT, Routing, Tables) run across the top; the **Diagnostics** console is the collapsible section along the bottom. Every change made in a device modal only takes effect after **Apply**.
- Back the work up regularly: **☰ → Generate URL/State → State Code**, then paste the code into the lab notebook. Pasting a saved code back into that same modal restores the topology.

## Pre-Lab - ENE Starting Point
Rather than building the canvas from nothing, start from the project below. It arrives with the devices placed, named, and wired, **Advanced** mode already on, and **nothing configured** - every address, route, NAT rule, and DHCP pool is still yours to work out.

1. Open the starter: **[ENE Starting Point - ITS-2300-LAB-DHCP](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMARACQGEAFAAgFoqycBLNBAFyqQQBMqBlNAE5hB2EAHcAzgDlUGSCACSAFV41oAZgAMmmgBkAggCEapSqNYTM0TdABsNTQA4HAFiWaAjJHUBWSD9sAOkcATkcALXMAewAHKJwogHMATyhQCBh4AGNOMCRLSGAAX2yogFc2QQLQLKYWVih1eAlBYQEoD3gBctYRTJAAM0YBNDEkHBwO5rFGViyACyg4EFryriX4AC8ohDlOkAkEFA6SkC40MEYstAKAbVBGdflzsAB9TXwPAHYcriRzZIxOQrBJldbwAAeUBc1ngqUgtk08HmUQkrGQ6EwDDWHlEWR2Q0SaSKJQeTzOF3eHg8Lk+jkcAKBmG6ZV67Uh0NhIHhGiRIBRaIxwIASrjSghCWkQIxKgIBkhrtUQGhWPNNMT4Cr5rjCiSSbAyZgXq8fNBHAMfJoBuCQKxAcCJDM5osOZAYXz4S5tMjUejZJheE6FmKVgTGETdaTpeTjbYvrZ8PgsrYQozgbVmGxRFCYN7uVAAnyBX7MfIKGQQ-iJeGpSgFZhTf4XJBtN5DP4-PofHj4lF2vIYmUBDEcBh9YbnpTE19HFwXCEXGnMBn6tmoLYvXCC4ifYL-WWyNAe9WI6A61kG9Amy3NJAiF9IB59N4AKI9hL9kCD4ejkAkgC6uAygA1ncE4gLoIb-IUFKXNcCgxpSHzfL8-zwHEAgNPIaDqqchAwS8VxoAhRpIdStIePSogYVhyqqrhUaPJguhHvA0GgIR8GIW8ng0nSDLoX2tFarieFSpxxHcSaZoWlaNo0ZgomMeSujqKI7GwURJGTm8cYJkmKbUUJmA4X+8D4RxFxaVJprmpa1pGZhVh-spzGLmx4lWVxpFvNOs7zu5X7GdhuHmZ5cGST50l2XJjm0WpAFbDsNxQLcgG2mgEIWKl6VIFweQINcTysAIZRoCSQA)**
2. A **Submission link detected** dialog appears. Choose **Open in a new project**. This happens every time, even on a browser that has never run ENE, because ENE always has an empty project of its own open.
3. Confirm the **Project pulldown** reads ``ITS-2300-LAB-DHCP`` and the **Advanced** badge is red.

The starter provides:
- ``Cloud1``, ``R1``, ``Switch1``, ``PC1``, and ``PC2`` on the canvas with the hostnames the IP Grid uses
- Every wire in the Network Diagram: ``Cloud1 e0`` to ``R1 eth0``, ``R1 eth1`` to ``Switch1`` port 1, and both clients onto ``Switch1`` ports 2 and 3
- The cloud on the **Ohio University** ISP, still carrying its stock gateway address

The starter deliberately leaves for you:
- Every IP address, mask, default route, NAT rule, and the whole DHCP server
- Both router NICs administratively **down**
- Both clients unaddressed, so ``dhclient`` is still yours to run

## Task 1 - Network IP Grid

1. Complete the following IP Grid, with the following policy.
- Access https://www.its.ohio.edu/randonet and generate a size /22 random **PRIVATE** network (check the little box for Private).
    - Generate a /22 mask for your random network
    - Use that network for LAN1 and LAN2

- Subnetting Requirements:
    - LAN1 needs to be large enough for *at least* 50 hosts
    - Allow for at least one other network for future growth (i.e., don't allocate all the addresses in the /22 to LAN1)

### Lab Network Conventions (aka Local Best Practices)
These conventions MUST be used for IP address assignment. These conventions will be in effect for all assignments for the entire semester.
- A. Default Gateway (Router) will use the last usable address in the IP Network
- B. All other static assigned IPs (including other routers that are not the default gateway) start at the beginning of the range
- C. DHCP pools between the statically addressed clients and the Default Gateway
- D. Unless stated otherwise, use the following DNS Name servers: 132.235.132.73, 132.235.132.79

> [!NOTE]
> **Usable** means every address in the network except the network address (all host bits 0) and the broadcast address (all host bits 1). ENE will not put either one on an interface or at either end of a DHCP pool. Two prefix lengths have neither, and ENE accepts every address in them with a warning: a **/31** holds two usable addresses for a point-to-point link between exactly two devices (RFC 3021), and a **/32** is a single-address host route (RFC 4632) with no neighbors on its link.

**HINT:** Think about the "goto" (/24) subnet sizes. Don't overcomplicate the process.

Variables, such as **X** and **Y**, are provided to the student on Canvas. Blanks on the chart need to be derived from information provided and filled in by the student.

Resources
|Name | Interface | IP/Mask
|-----|---------------|------
|Student WAN Addr ||132.235.205.X/25
|Internal Network || **\<RandoNet Network>**

IP Grid
|Name | Interface | IP/Mask
|-----|---------------|------
|**WAN** |
|R1 | eth0 | 132.235.205.**X**/25
|Cloud1 (WAN Gateway) | e0 | 132.235.205.**Y**
||
|Total IP Allocation        ||**\<RandoNet Network>**|
||
|**LAN1 Network**
|DHCP Pool Start|           |
|DHCP Pool Stop|            |
|R1 (LAN1 Gateway)|eth1 |
||
|**LAN2** (Future Growth)   |

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 1 - Task 1 - Pre-Lab IP Grid Report Question:** Copy the IP Grid you completed in Step 1 into the LMS quiz. Report a value for every blank: the `<RandoNet>` /22 total allocation, the LAN1 network number and mask, the LAN1 DHCP Pool Start and DHCP Pool Stop addresses, the `R1 eth1` LAN1 gateway address, and the LAN2 network you are holding for future growth. IP Grid must follow the Lab Network Conventions and requirements.

## Task 2 - Develop the R1 Configuration Plan

2. Develop a configuration plan for Cloud1 and R1: the ordered list of settings to enter into ENE, drafted in Notepad so it can be worked through quickly at the keyboard. It will need the WAN address, the LAN1 address, a default route, and NAT. **Note:** This is a **NEW** plan. It's not the same as the previous labs.

|Where in ENE | Setting | Planned value
|-----|---------------|------
|Cloud1 → Configure ISP → ISP | ISP | Ohio University
|Cloud1 → Configure ISP → ISP | Gateway IP / CIDR (cloud's e0) |
|Cloud1 → Configure ISP → ISP | DNS servers (comma list) |
|R1 → Interfaces → eth0 | Description |
|R1 → Interfaces → eth0 | IP / CIDR |
|R1 → Interfaces → eth1 | Description |
|R1 → Interfaces → eth1 | IP / CIDR |
|R1 → Routing → Static Routes | Destination CIDR |
|R1 → Routing → Static Routes | Next-hop IP |

3. Include the network address translation (NAT) settings below in the plan. **Note:** In these settings, you will use the entire **\<RandoNet>** network number. It's needful in this situation. Later Labs will explain and explore this idea further.

|Where in ENE | Setting | Planned value
|-----|---------------|------
|R1 → NAT | Enable NAT (masquerade) | checked
|R1 → NAT | NAT outbound traffic on | eth0
|R1 → NAT | Internal networks to NAT | **\<RandoNet>**/22

4. See the Draw.io step at the end of this lab and create the appropriate Draw.IO drawing for pre-lab turn-in.

![](./images/Pre-Lab-Deliverable.png)

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 2 - Task 2 - R1 Configuration Plan Report Question:** Into the LMS quiz paste both tables from Step 2 and Step 3, with your real addresses substituted for all of the `<>` placeholders and every blank filled in.

## Task 3 - Plan the DHCP Server

5. Plan the DHCP pool that R1 will serve on LAN1. Look carefully at the addresses to make sure the values agree with the IP Grid from Task 1. Use the [ITS Network Cheatsheet](https://github.com/OHIO-ECT/Lab-Notebook-Cheat-Sheet) for help!

|Where in ENE | Setting | Planned value
|-----|---------------|------
|R1 → Services → DHCPv4 server | Enable DHCP server | checked
|pool on eth1 | Subnet (CIDR) |
|pool on eth1 | Default gateway offered |
|pool on eth1 | DNS server offered | 132.235.132.73
|pool on eth1 | Secondary DNS (optional) | 132.235.132.79
|pool on eth1 | Lease duration (seconds) | 120
|pool on eth1 | Pool start IP |
|pool on eth1 | Pool end IP |

The following is an **example** of a filled-in pool, but not the answer for this lab.

```
Subnet (CIDR):            192.168.1.0/24
Default gateway offered:  192.168.1.254
Pool start IP:            192.168.1.10
Pool end IP:              192.168.1.253
```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 3 - Task 3 - DHCP Server Plan Report Question:** Into the LMS quiz paste the table you built in Step 5 with every blank replaced by the real values from your Task 1 IP Grid. Then answer: which address did you use for **Default gateway offered**, and why do Lab Network Conventions B and C mean the pool cannot start at the first usable address of the subnet or end at the last one?

## Task 4 - Build and Verify the WAN

6. Open the **ENE Starting Point** from the Pre-Lab if it is not already loaded. The **Project pulldown** should read ``ITS-2300-LAB-DHCP``. Check it against the Network Diagram: ``Cloud1``, ``R1``, ``Switch1``, ``PC1``, and ``PC2`` are all present and wired. **DO NOT** run ``dhclient`` on PC1 or PC2 YET!
    - To build this from an empty canvas instead, drag one **Cloud**, one **Router**, one **Switch**, and two **Clients** from the Templates panel onto the canvas.
    - Wire the cloud's ``e0`` to the router's ``eth0``, the router's ``eth1`` to a switch port, and each client's ``e0`` to a switch port. Any free switch port works; the diagram and the starter both use ports ``1``, ``2``, and ``3``.

7. Confirm **Advanced** mode is on for this project. The **Advanced** badge sits to the right of the ENE brand mark in the toolbar and is red when on; the starter arrives with it on, so click it only if it reads gray. The cloud's ISP configuration is only reachable in Advanced mode.

8. Work through the Task 2 plan, **EXCEPT** the DHCP settings from Task 3. Note: This assumes it all works! Ask for help if it does not.
    - Right-click **Cloud1 → Configure ISP → ISP** tab, set the gateway and DNS servers, then **Apply**. The cloud's network number is derived from the gateway address that was just typed, which is exactly how a real interface behaves.
    - Double-click **R1 → Interfaces**, expand ``eth0`` and ``eth1``, set each description and address, and switch each **NIC** toggle to **UP**. A freshly dropped router has every interface administratively down. Click **Apply**.
    - On the **Routing** tab, open the **Static Routes** section and click **Add Default Route**. The destination fills in as ``0.0.0.0/0``; type the WAN gateway as the next-hop. Click **Apply**.
    - On the **NAT** tab, check **Enable NAT (masquerade)**, set the outbound interface, and click **+ Add internal network** to add the **\<RandoNet>**/22 network. Click **Apply**.

    **Note:** If the cloud lights up with a yellow halo, its gateway address does not sit inside the subnet of anything it is wired to. Hover the cloud to read the warning. Fix the address rather than ignoring it.

9. Ping the default gateway and a known good IP address from R1. This should work. Run these from the **Diagnostics** console, the collapsible section at the bottom of the R1 modal. Click **Diagnostics** to expand it, then type at the ``R1>`` prompt. Each ping sends four packets and then prints its packet loss and round trip summary.

    ```
    ping 132.235.205.<Y>
    ping 8.8.8.8
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 4 - Task 4 - R1 Connectivity Verification Report Question:** Into the LMS quiz paste the command and every line of output for both pings from Step 9. The ``R1>`` prompt must be visible, and each ping must include its packet-loss and round-trip time summary lines. Then answer, what does a successful ping to 8.8.8.8 prove about your configuration that a successful ping to the WAN gateway alone does not?

## Task 5 - LAN1 DHCP Clients and Packet Sniffing

10. Apply the DHCP portion of the plan. Double-click **R1 → Services**, expand **DHCPv4 server**, check **Enable DHCP server**, click **+ Add DHCP pool**, set the pool's interface to ``eth1``, and fill in every field from the Task 3 table. Click **Apply**. If the Apply button reports an error, **STOP** and ask for assistance!

11. Start a packet capture. Right-click the link between **R1 eth1** and **Switch1** and choose **Sniff**. A capture window opens with a dotted yellow connector back to the link it is watching. Type ``dhcp`` in the filter box at the top left; the border turns green when the filter parses.

12. Double-click **PC1** to open its shell and run the commands below to start the DHCP process. The ``-d`` flag prints a per-packet decode of the exchange alongside the animation on the canvas. Confirm with ``show ip`` that PC1 got an IP and settings.

    ```
    dhclient -d
    show ip
    ```

13. Test connectivity with a ping to a reliable IP address and to a DNS name, and save the output.

    ```
    ping 8.8.8.8 -c 4
    ping google.com -c 4
    ```

14. Double-click **PC2** and give it a lease as well.

    ```
    dhclient
    ip a
    ```

15. Watch the capture window and force a lease renewal on PC2. This sends a REQUEST/ACK pair with no DISCOVER or OFFER, which is exactly what a client does partway through its lease. Confirm the Request/ACK pair was captured.

    ```
    dhclient /renew
    ```

16. Issue the ``dhclient -r`` command on PC2 to release the lease, and check the capture window to ensure that the DHCP Release packet was captured.

17. Issue the ``dhclient`` command again and note the new DHCP packets. Run ``ip a`` a second time to see the new lease.

    ```
    dhclient
    ip a
    ```

18. Read the capture. Use the **Copy** button in the capture window to copy the table as text, or select just the rows you need first. When you are finished, close the capture window.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 5 - Task 5 - PC1 DHCP Client Report Question:** Into the LMS quiz paste the command and every line of output for the ``dhclient -d`` and ``show ip`` from Step 12 and both pings from Step 13. The ``show ip`` output must show an address that falls inside the LAN1 DHCP pool range from your Task 1 IP Grid, along with your LAN1 gateway and name server, and each ping must show its round-trip/packet-loss summary. Then answer which piece of information handed out by the DHCP server made the ping to 8.8.8.8 possible?

> **Lab Question 6 - Task 5 - DHCP Renewal Packet Capture Report Question:** Copy from the capture window the two rows for the Request/ACK renewal pair you captured in Step 15 and paste both rows into the LMS quiz. Then answer why is the renewal Request sent directly to the DHCP server instead of being broadcast the way the original DHCP Discover was?

> **Lab Question 7 - Task 5 - PC2 Release and Renew Report Question:** Into the LMS quiz paste the command and every line of output for the ``ip a`` from Step 14 and the second ``ip a`` from Step 17. Both must show the ``e0`` stanza with its address and its DHCP lease line. Then answer: what is the MAC (ether) address of PC2's ``e0``, how long is the lease, and which device handed it out?

## Task 6 - Reservations and Exclusions

19. Find PC1's MAC address in two places: run ``ip link`` at the PC1 shell, and open **R1 → Services → DHCPv4 server** and read the leases table at the bottom of that section (Iface / MAC / IP / Hostname).

20. Write down the address PC1 currently holds, then re-request the lease at the PC1 shell **without** releasing it first. The server keys its lease records on the client's MAC address, so it hands back the address it already has on file for that MAC. This binding between one MAC and one address is what a DHCP reservation makes permanent.

    ```
    dhclient
    show ip
    ```

21. Reserve space at the bottom of LAN1 for statically addressed hosts. Open **R1 → Services → DHCPv4 server**, expand the ``eth1`` pool, and raise **Pool start IP** so the first ten usable addresses of the subnet sit outside the pool. Click **Apply**. Addresses outside the pool are never handed out, which is how a network reserves them for equipment that must keep the same address.

22. Put PC2 on one of the addresses you just excluded. At the PC2 shell, release the lease, replace it with a static configuration from that reserved block, then confirm it still reaches the outside world.

    **Note:** the address, mask, and gateway all come from the Task 1 IP Grid.

    ```
    dhclient -r
    ip <reserved address>/<mask> <LAN1 gateway>
    ip dns 132.235.132.73
    ping 8.8.8.8 -c 4
    ```

    **Note:** the Linux commands work too, in two steps: ``ip addr add <reserved address>/<mask> dev e0`` sets the address, then ``ip route add default via <LAN1 gateway>`` sets the default gateway. Either way, ``ip route`` shows the gateway on the ``0.0.0.0`` line flagged ``UG``.

23. Return to PC1 and re-run ``dhclient`` to confirm it still receives an address, and that the address falls inside the narrowed pool.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 8 - Task 6 - Reservations and Exclusions Report Question:** Into the LMS quiz paste PC1's MAC address from Step 19, the ``show ip`` output from Step 20 showing the address PC1 held before and after the re-request, the new **Pool start IP** from Step 21, and the command and output for the static configuration and ping on PC2 from Step 22. Then answer: where did you find the MAC address, and why do the Lab Network Conventions put the excluded block at the low end of the subnet instead of the high end?

## Task 7 - DHCP Information Gathering

24. Open **R1 → Services → DHCPv4 server** and read the leases table one more time. Compare the number of rows against the number of addresses in the pool you narrowed in Step 21.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 9 - Task 7 - DHCP Server Leases Report Question:** Copy every row of the R1 leases table from Step 24 into the LMS quiz, including the Iface, MAC, IP, and Hostname columns. Then answer: how many addresses are leased and how many are still available in the pool, and why does PC2 no longer appear in the table?

## As-Built

25. Annotate the finished topology. Drag two **Zone** objects from the Templates panel onto the canvas and size them so one surrounds the cloud-to-R1 link and one surrounds LAN1. Double-click a zone to rename it (``WAN``, ``LAN1``), and right-click it to pick its color. Drag a **Text** object into each zone; the WAN text holds that network number with mask, and the LAN1 text holds the network number with mask plus the DHCP pool range. These are the same "LAN squares" the Draw.io diagram needs.

26. Capture and export the finished work.
    - **☰ → Save PNG** downloads the annotated canvas as a PNG.
    - **☰ → Generate URL/State → URL** produces the single-line submission URL for the project.

### Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 10 - As-Built - ENE Canvas Report Question:** Attach the PNG from Step 26 to the LMS quiz. It must show the whole topology from the Network Diagram (Cloud1, R1, Switch1, PC1, and PC2) with the WAN and LAN1 zones labeled.

> **Lab Question 11 - As-Built - Final IP Table Report Question:** Create a table/chart (in Excel or Google Sheets) similar to the blank chart below, expanding your Task 1 IP Grid to show the addresses actually used by each of the devices during the lab. Use one row per Ethernet adapter and name every device. Note that R1 is a multi-NIC device and gets a separate row for each of its two interfaces, while PC1 and PC2 are single-NIC devices with one row each. Copy the completed table into the LMS quiz.

|Name |Interface| Address/Mask|
|---  |--- |--------|
|**WAN**
|R1|eth0|132.235.205.**X**/25
|Cloud1 (WAN Gateway)|e0|132.235.205.**Y**
||
|**LAN1 Network**
|R1 (LAN1 Gateway)|eth1|
|DHCP Pool Start ||
|PC1|e0|
|PC2 (static, reserved block)|e0|
|DHCP Pool Stop ||
|**LAN2** (Future Growth)|

> **Lab Question 12 - As-Built - Draw.io Network Diagram Report Question:** Using information from Draw.IO from lecture/lab/YouTube, develop a network diagram of this project in Draw.io. It will include:
> - Use shapes from ITS scratchpad
> - Turn in as a PNG file
> - Place interface names on the diagram in the appropriate places
> - Place IPv4 IPs on the diagram for all objects with the appropriate interface name
> - Add a colored background to denote networks and add network numbers with a mask to the colored squares
> - **NEW:** Inside colored LAN squares denote DHCP range(s) in use for that LAN
>
> Export the drawing as a PNG file and upload it to the LMS quiz.

> **Lab Question 13 - As-Built - R1 Configuration Report Question:** The plan you turned in for Lab Question 2 and Lab Question 3 was the *plan*. This question asks for the **as-built**, meaning the configuration the router is actually running now that the lab works. Turn in two items: the finalized tables with every value corrected to what R1 and Cloud1 are actually carrying, and the submission URL from Step 26 pasted into the LMS quiz as text.
