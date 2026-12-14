## IPv4 Subnetting

### Goals
- Client and Router Configuration Basics
- Design and Implement New LAN Segment
- Provide answers for all **Lab Report Questions** into the LMS

### PreLab
- Thursday Pre-Lab Checkpoint. This lab has a checkpoint that students need to be at **BEFORE** the Thursday lab session. This will be checked by the instructor or lab assistant. At the beginning of the Thursday lab session, students must show their completed IP Grid and Draw.IO diagram to the instructor or lab assistant.
- Load the **ENE Starting Point** below before the Thursday session so lab time goes to configuration instead of cabling.

### Resources
- **ENE (ECT Network Emulator)** - https://www.its.ohio.edu/ene
- ENE in-app help: **☰ → Help** for the quick reference, **☰ → More ▸ → Docs** for the full guide
- [ECT Tech Nuggets](https://www.youtube.com/@ecttechnuggets9126/featured) videos on YouTube:
- [ECT Tech Nugget - N2.1 - IPv4 Subnetting - Part 1](https://www.youtube.com/watch?v=uwa7w37LhF0)
- [ECT Tech Nugget - N2.1 - IPv4 Subnetting - Part 2](https://www.youtube.com/watch?v=K-yAX1OHNSI)
- [ECT Tech Nugget - N2.3 - IPv4 Subnetting - Binary Method](https://www.youtube.com/watch?v=A_JbKcmjyts)
- Draw.io source for the example diagram - [ene-topology.drawio](./images/ene-topology.drawio)
- Tools from Previous labs
- Virtual Lab Notebook and a text editor
- Subnet calculator - http://www.its.ohio.edu/ipcalc

### Working in ENE
Read this before starting. ENE runs entirely in the browser, so a few habits keep work from being lost.

- ENE autosaves the active project into the browser it is running in. Use the **same browser on the same machine** for the whole lab, and do not clear site data.
- The **Project pulldown** (upper left) creates, renames, and switches projects.
- Devices drag onto the canvas from the **Templates** panel on the left. Wire two devices by clicking a port dot on one device and then clicking a port dot on the other.
- **Double-click a router** to open its configuration modal. **Double-click a client** to open its Linux-style shell.
- Every change made in a device modal only takes effect after **Apply**.
- The router modal's tabs (Interfaces, NAT, Routing, Tables) run across the top; the **Diagnostics** console is the collapsible section along the bottom.
- Back the work up regularly: **☰ → Generate URL/State → State Code**, then paste the code into the lab notebook. Pasting a saved code back into that same modal restores the topology.

### Pre-Lab - ENE Starting Point
Rather than building the canvas from nothing, start from the project below. It arrives with the devices placed, named, and wired, **Advanced** mode already on, and **nothing configured** - every address, route, and NAT rule is still yours to work out.

1. Open the starter: **[ENE Starting Point - ITS-2300-LAB-Subnetting](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJABTABYACAZQFd8E0AXJgSwQHNsQB3AZwByqDJBBEAKtQC00AMwAGeVIAyAQQBCUug2ZtO3Jn0zR50AGxT5ADkvlx8gIyRZ5SAFYHAOjeyAnAC0DAHsAByCcII4ATyhQCBh4AGMkBDAkI0hgAF8koNoEJjQAJwzQRJxWNAKoWXg+YrBiqAd4IrzCoqg4EAAzViK0HiQcHGa6nlYmRIALMZByvIATLvgALyDGOb4EFGackEW0MFZEtAyAbVBWZdFDsAB9NzR8HvJfHwMokJF5iNpl+AADyg5BM8BikDM8ng0yCfCYyHQmAAwn9Fg5uIkNn0uJksjkrjcDkdHok3PJ8GZkp9vpg2rQOtxgZBQdCQBDoOSYXCEcJMAAlDG5BA42IgdgdHpIU6lEDMabyWL7eUYvH4gniol3e5mHoKNy+RKK+BML4-cqVapArqKcEg8hs2HwxE-EjIoXzbGsXGgFDSzBuaDuVyKSDqNyQKwAUUjADFMeEgp1RCFaEUQjgMPjYITMNq0D1rPJEtBfDTzRUqkwmVAzA67Sz6yAnbykaI3dAEyLvWK-YkA0G3CH5JHVJBYyOAOzx3IRZMgVPpzMgfEAXVw7AA1hdc6JlB6kGK7ic0EQtSSni83h94GEitXRGhFftCJlicdTme8xeyRSqYfbyTB85SYBUVw1a5MGUTt4EPN9j0-c8HjcX9KWpQD70wFUV3gV9QAQ08kJ1PV5ANI1uDvYCn3A9cQHWRgLlowpAUMKBzlopBFjSBBThuJgiloNB8SAA)**
2. A **Submission link detected** dialog appears. Choose **Open in a new project**. This happens every time, even on a browser that has never run ENE, because ENE always has an empty project of its own open.
3. Confirm the **Project pulldown** reads ``ITS-2300-LAB-Subnetting`` and the **Advanced** badge is red.

The starter provides:
- ``Cloud1``, ``R1``, ``PC1``, and ``PC2`` on the canvas with the hostnames the IP Grid uses
- The WAN wire (``Cloud1 e0`` to ``R1 eth0``) and the LAN1 wire (``R1 eth1`` to ``PC1 e0``)
- The cloud on the **Ohio University** ISP, still carrying its stock gateway address

The starter deliberately leaves for you:
- Every IP address, mask, default route, and NAT rule
- Both router NICs administratively **down**
- ``eth2`` and the wire to ``PC2``, which are added in Task 4

### Lab Network Conventions (aka Local Best Practices)
These conventions MUST be used for IP address assignment. These conventions will be in effect for all assignments for the entire semester.
- A. Default Gateway (Router) will use the last usable address in the IP Network.
- B. All other static assigned IPs (including other routers that are not the default gateway) start at the beginning of the range.
- C. DHCP pools between the statically addressed clients and the Default Gateway.
- D. Unless stated otherwise, use the following DNS Name servers: 132.235.132.73, 132.235.132.79<br><br>

> [!NOTE]
> **Usable** means every address in the network except the network address (all host bits 0) and the broadcast address (all host bits 1). ENE will not put either one on an interface or at either end of a DHCP pool. Two prefix lengths have neither, and ENE accepts every address in them with a warning: a **/31** holds two usable addresses for a point-to-point link between exactly two devices (RFC 3021), and a **/32** is a single-address host route (RFC 4632) with no neighbors on its link.

**HINT:** Think about the "goto" subnet size discussed in lecture. Don't over-complicate the process!

### Task 1 - IP Grid
1. **Part of your Pre-Lab** - Subnet 10.40.0.0/16 into two networks for use in LAN1 and LAN2. Create an IP Grid using a table/chart (Excel or Google Sheets) with the info from the chart below. Copy the conventions listed below into your lab notebook, as they are expected for all subnetting assignments in this course.
- The value for **X** is supplied to the student on Canvas, see section labeled **Student IP Lab Data**. Students will need to look up their gHost IP address from the email provided by the instructor at the beginning of the semester. Do **not** use someone else's IP address!
- The value of **Y** is derived from knowledge gained earlier (lecture/video/etc).
- Blanks on the chart need to be derived from information provided and filled in by the student.

#### IP Resources Assigned to Student
|Name |  IP/Mask
|-----|------
|Internal Network | 10.40.0.0/16
|Student WAN Address (See Canvas for Student IP Assignments) |132.235.205.**X**/25
|Gateway for WAN Address (student derived using course conventions) |132.235.205.**Y**/25

#### IP Grid - To be completed by the student as part of the Pre-Lab
|Name | Interface | IP/Mask
|-----|---------------|------
|**WAN** |
|Cloud1 (WAN Gateway) | e0 | 132.235.205.**Y**
|R1 | eth0| 132.235.205.**X**
|**LAN1** |
|R1 (LAN1 Gateway) |eth1
|PC1 |e0
|**LAN2** |
|R1 (LAN2 Gateway) |eth2
|PC2 |e0

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.
> **Lab Question 1 - Pre-Lab - IP Grid Question:** Copy the drafted table into the LMS quiz.

2. Open the **ENE Starting Point** from the Pre-Lab if it is not already loaded. The **Project pulldown** should read ``ITS-2300-LAB-Subnetting``.

3. Check the starter against the network diagram below, and build anything it does not already carry. Also create the appropriate Draw.IO drawing for the pre-lab turn-in.
    - ``Cloud1``, ``R1``, ``PC1``, and ``PC2`` are already on the canvas with the hostnames the IP Grid uses.
    - The cloud's single port (``e0``) sits on the *bottom* edge of its icon. Router and client ports sit on the top and bottom edges.
    - The WAN wire (``Cloud1 e0`` to ``R1 eth0``) and the LAN1 wire (``R1 eth1`` to ``PC1 e0``) are already drawn. The router ships with ``eth0`` and ``eth1`` only, so ``eth2`` and the wire to ``PC2`` get added in Task 4.
    - To build this from an empty canvas instead, drag one **Cloud**, one **Router**, and two **Clients** from the Templates panel and wire them the same way. Wire two devices by clicking a port dot on one and then a port dot on the other.

4. **Draft the network diagram.** Using information from Draw.IO from lecture/lab/YouTube, plan a network diagram of this project in Draw.io. The drafted diagram will include:
    - Use shapes *ONLY* from the ITS Scratchpad
    - Make sure the background is set to white
    - Include all relevant interface and IP addressing information that can be planned in advance

    It should look similar to the diagram shown below.<br>
    ![](./images/ene-topology.png)

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.
> **Lab Question 2 - Pre-Lab - Network Diagram Question:** Export the drafted diagram as a PNG file and upload it to the LMS quiz.

5. Create a draft of a complete **R1 configuration plan** for this project: every setting that will be entered into ENE, in the order it will be entered, with every placeholder (X, Y, A, B, G, S) replaced by a real value taken from the draft IP Grid. Use the table below as the template.

|Where in ENE | Setting | Planned value
|-----|---------------|------
|Cloud1 → Configure ISP → ISP | ISP | Ohio University
|Cloud1 → Configure ISP → ISP | Gateway IP / CIDR (cloud's e0) |
|Cloud1 → Configure ISP → ISP | DNS servers |
|R1 → Interfaces → eth0 | Description |
|R1 → Interfaces → eth0 | IP / CIDR |
|R1 → Interfaces → eth1 | Description |
|R1 → Interfaces → eth1 | IP / CIDR |
|R1 → Interfaces → eth2 | Description |
|R1 → Interfaces → eth2 | IP / CIDR |
|R1 → Routing → Static Routes | Destination CIDR |
|R1 → Routing → Static Routes | Next-hop IP |
|R1 → NAT | NAT outbound traffic on |
|R1 → NAT | Internal network to NAT |

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.
> **Lab Question 3 - Pre-Lab - R1 Configuration Plan Report Question:** Paste the pre-lab configuration plan into the LMS quiz.

### Pre-Lab Checkpoint
At this point, students should have completed the following items for the Pre-Lab Checkpoint:
- Completed IP Grid
- Completed Draw.IO Diagram<br>
![](./images/Pre-Lab-Deliverable.png)

**Students who proceed beyond this point without the lab instructor checking work risk needing to start over.**

### Task 2 - Set Up the WAN
6. Confirm **Advanced** mode is on for this project. The **Advanced** badge sits to the right of the ENE brand mark in the toolbar and is red when on; the starter arrives with it on, so click it only if it reads gray. The cloud's ISP configuration is only reachable in Advanced mode.

7. Configure the cloud so it hands out the WAN network this student was assigned. Right-click **Cloud1 → Configure ISP → ISP** tab and set:

 **Note:** Y (gateway) must be replaced with the personalized value from the IP GRID.

 ```
 ISP:                            Ohio University
 Gateway IP / CIDR (cloud's e0): 132.235.205.Y/25
 DNS servers (comma list):       132.235.132.73, 132.235.132.79
 ```

 Click **Apply**. The cloud's network number is derived from the gateway address that was just typed, which is exactly how a real interface behaves.

 **Note 2:** If the cloud lights up with a yellow halo, its gateway address does not sit inside the subnet of anything it is wired to. Hover the cloud to read the warning. Fix the address rather than ignoring it.

8. Configure R1's WAN interface. Double-click **R1 → Interfaces** tab, expand ``eth0``, and set:

 **Note:** X (student IP) must be replaced with the personalized value from the IP GRID.

 ```
 Description (optional): WAN
 Addressing:             Static
 IP / CIDR:              132.235.205.X/25
 NIC:                    UP
 ```

 A freshly dropped router has every interface administratively **down**, so the NIC toggle has to be switched on. Click **Apply**.

9. Give R1 a default route out the WAN. Go to the **Routing** tab, open the **Static Routes** section, and click **Add Default Route**. The destination fills in as ``0.0.0.0/0``; type the next-hop.

 **Note:** Y (gateway) must be replaced with the personalized value from the IP GRID.

 ```
 Destination CIDR: 0.0.0.0/0
 Next-hop IP:      132.235.205.Y
 Description:      default
 ```

 Click **Apply**.

10. Add the NAT configuration to R1 so the private internal network can reach the outside world. Go to the **NAT** tab and set:

 ```
 Enable NAT (masquerade):  checked
 NAT outbound traffic on:  eth0
 Internal networks to NAT: 10.40.0.0/16     (+ Add internal network)
 ```

 Click **Apply**. Without this, ENE's path validator refuses to carry a 10.40.x.x source toward the cloud, exactly the way a real ISP would drop it.

11. Confirm eth0 is up and carrying the assigned WAN address, test the WAN side by pinging its gateway, and then test outside world connectivity by using ping and traceroute with a "known good" AKA reliable address (8.8.8.8 in this case). Run these from the **Diagnostics** console, the collapsible section at the bottom of the R1 modal. Click **Diagnostics** to expand it, then type at the ``R1>`` prompt. Each ping sends four packets and then prints its packet loss and round trip summary.

 **Note:** Y (gateway) must be replaced with the personalized value from the IP GRID.

 ```
 show ip route
 ping 132.235.205.Y
 ping 8.8.8.8
 trace 8.8.8.8
 ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 4 - Task 2 - WAN Configuration Report Question:** Use output for all four commands from step 11, paste into the LMS quiz. The paste must show the ``R1>`` prompt, a connected (``C``) route for the personal 132.235.205.**X**/25 WAN network plus the static default route, and the packet loss and round trip summary for each ping.

### Task 3 - LAN1 Network

12. Configure R1 ``eth1``. Double-click **R1 → Interfaces**, expand ``eth1``, and set:

 **Note:** A, B, and S must be replaced with information from the IP Grid.

 ```
 Description (optional): LAN1
 Addressing:             Static
 IP / CIDR:              10.40.A.B/S
 NIC:                    UP
 ```

 Click **Apply**.

13. Double-click **PC1** to open its shell and configure the static IP from the IP GRID. The ``ip`` command takes the address with its prefix followed by the gateway.

 **Note:** R, Q, S, and the gateway address must be replaced with information from the IP Grid.

 ```
 hostname PC1
 ip 10.40.R.Q/S <gateway IP>
 ip dns 132.235.132.73
 ```

 **Note:** the Linux commands work too, here and on PC2 below, in two steps: ``ip addr add 10.40.R.Q/S dev e0`` sets the address, then ``ip route add default via <gateway IP>`` sets the default gateway. Either way, ``ip route`` shows the gateway on the ``0.0.0.0`` line flagged ``UG``.

14. Confirm that PC1 is carrying the planned address and can ping its gateway IP and the outside world ("known good" IP).<br>

 **Note:** 10.40.A.B is the LAN1 gateway address configured on R1 ``eth1`` in step 12.

 ```
 show ip
 ping 10.40.A.B -c 4
 ping 8.8.8.8 -c 4
 ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 5 - Task 3 - LAN1 Network Report Question:** Use output for all three commands from step 14, paste into the LMS quiz. The paste must show PC1's static address, mask, and gateway matching the IP Grid, and the reply lines with round trip times for both pings.

### Task 4 - LAN2 Network

15. Using what was learned in Task 3, add and configure R1 ``eth2`` for LAN2. A new router starts with ``eth0`` and ``eth1`` only, so open **R1 → Interfaces** and click **+ Add interface** first. Wire the new ``eth2`` port to PC2's ``e0`` on the canvas.

16. At the **PC2** shell, configure it with an IP from the LAN2 network, see IP Grid. Use the following commands as a template.

 **Note:** A, B, and S must be replaced with information from the IP Grid.

 **Note 2:** 10.40.A.G is the gateway IP for LAN2.

 ```
 hostname <PICK A HOSTNAME>
 ip 10.40.A.B/S 10.40.A.G
 ip dns 132.235.132.73
 ```

17. Confirm ping to its gateway IP and the outside world ("known good").

18. Use the following commands at the PC2 shell to show the hostname, addressing, and routing table.

 ```
 hostname
 ip a
 ip route
 ```

 Then show the routing table on R1 from the **Diagnostics** console at the bottom of its modal.

 ```
 show ip route
 ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 6 - Task 4 - LAN2 Network Report Question:** Use output for all four commands from step 18, paste into the LMS quiz. The paste must show the hostname set in step 16, the static 10.40.x.x LAN2 address and mask from the IP Grid, and connected routes for eth0, eth1, and eth2 plus the static default route in the R1 table.

## Task 5 - As-Built

19. Annotate the finished topology. Drag three **Zone** objects from the Templates panel onto the canvas and size them so one surrounds the cloud-to-R1 link, one surrounds LAN1, and one surrounds LAN2. Double-click a zone to rename it (``WAN``, ``LAN1``, ``LAN2``), and right-click it to pick its color. Drag a **Text** object into each zone and set it to that zone's network number with mask. These are the same "LAN squares" the as-built Draw.io diagram needs.

20. Capture and export the finished work.
    - **☰ → Save PNG** downloads the annotated canvas as a PNG.
    - **☰ → Generate URL/State → URL** produces the single-line submission URL for the project.

> **Lab Question 7 - As-Built - IP Grid Report Question:** Now that the network is built and tested, finalize the IP Grid drafted in the Pre-Lab. Correct any value that changed while building and testing, then fill in one row per Ethernet adapter for every device in the project. Copy the completed AND CORRECTED (if needed) IP Grid from Task 1 into the LMS quiz text field using the table below. Which interfaces hold the last usable address in their network, and why do the Lab Network Conventions put the default gateway there?

|Name | Interface | IP/Mask
|-----|---------------|------
|**WAN** |
|Cloud1 (WAN Gateway) | e0 |
|R1 | eth0|
|**LAN1** |
|R1 (LAN1 Gateway) |eth1
|PC1 |e0
|**LAN2** |
|R1 (LAN2 Gateway) |eth2
|PC2 |e0

> **Lab Question 8 - As-Built - Network Diagram Report Question:** Now that the network is built and tested, finalize the Draw.io network diagram drafted in the Pre-Lab so that it matches the addresses actually configured. Using information from Draw.IO from lecture/lab/YouTube, develop a network diagram of this project in Draw.io. It will include:
> - Only use shapes from ITS scratchpad (text field and rectangles for networks from elsewhere is acceptable)
> - Turn in as a PNG file
> - Include interface names on the diagram in the appropriate places
> - Place IPv4 IPs on the diagram for all objects with the appropriate interface name
> - **NEW** Add a different colored background rectangle to denote different networks called "LAN Squares". Add network numbers with mask to the colored squares
>
> Export the drawing as a PNG file and upload it to the LMS quiz.

> **Lab Question 9 - As-Built - R1 Configuration and Submission Report Question:** Now that the network is built and tested, turn in three items: (a) the finalized configuration plan that was actually used on Cloud1 and R1, using the same table format as the Pre-Lab, (b) the PNG of the annotated ENE canvas from step 20, and (c) the submission URL from step 20 pasted into the LMS quiz as text.
