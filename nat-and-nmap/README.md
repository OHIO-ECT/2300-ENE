# NAT and NMap

## Goals
- Configure NAT on a router
- Perform network discovery and service probing
- Provide answers for all **Lab Report Questions** into the LMS

## Resources
- **ENE (ECT Network Emulator)** - https://www.its.ohio.edu/ene
- ENE in-app help: **☰ → Help** for the quick reference, **☰ → More ▸ → Docs** for the full guide
- Configuration examples from previous labs
- Draw.io sources for the diagrams below - [ene-nat-topology.drawio](./images/ene-nat-topology.drawio) and [ene-nat-topology-2.drawio](./images/ene-nat-topology-2.drawio)

## Working in ENE
Read this before starting. ENE runs entirely in the browser, so a few habits keep work from being lost.

- ENE autosaves the active project into the browser it is running in. Use the **same browser on the same machine** for the whole lab, and do not clear site data.
- The **Project pulldown** (upper left) creates, renames, and switches projects.
- Devices drag onto the canvas from the **Templates** panel on the left. Wire two devices by clicking a port dot on one device and then clicking a port dot on the other. To remove a wire, right-click it and delete it.
- **Double-click a router** to open its configuration modal. **Double-click a client or server** to open its Linux-style shell.
- The router modal's tabs (Interfaces, Services, NAT, Routing, Tables) run across the top; the **Diagnostics** console is the collapsible section along the bottom. Every change made in a device modal only takes effect after **Apply**.
- Back the work up regularly: **☰ → Generate URL/State → State Code**, then paste the code into the lab notebook. Pasting a saved code back into that same modal restores the topology.

## Pre-Lab - ENE Starting Point
Rather than building the canvas from nothing, start from the project below. It arrives with the devices placed, named, and wired, **Advanced** mode already on, and **nothing configured** - every address, route, DHCP pool, and NAT rule is still yours to work out.

1. Open the starter: **[ENE Starting Point - ITS-2300-LAB-NAT-NMAP](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMA5AQQBUACJBAEwoQFkkAHbEAdwGcjUNIQAkmQDKAWmgBmAAxTRAGRIAhUaTIqGJAApsALp0zQp0AGyipADjMAWMlICMkCccgyAdMeNSAWroD2zXxxfAHMATyhQCBh4AGNqMCR9SGAAX1jfAFcEHTQAJyTQGJwASzRsqAl4TjywPKg7eFzMnNyoOBAAM2LctHYkHBx6qvZinRiACyGQIsyaNvgAL18EPgaQTgQUerSQGjQwYpi0JIBtUGK5-j2wAH0pKyQaAFYpfCfdUOY+aaCMufgAB5QKyGeDhSCeeDjXycHTIdCYADCvxodjYMWWXWCERSaXOl12+xuVnM5gA7G8YtAPl9ME0Mi02EDICCpGC2i8oTC4bxMAAlNHpBBYiIgYrZPIdJBHAogNA6cZSHHweXjNHJHaq6ka3F4sUE643cxxCxoOzmGnfIqlcqA+rmNkgcFWKyO6Gw+HfTSIwXTTHFbHJEAoaWYJ7QSBPKwuKSQMnmRzOezowK+Vr8ZgZXLMHAYXGwfGYQ1ktBWMk0aDmJCWzDWso6JlQDyO52urke3n8b3UoUioMhmJhiNRmOQRQATkgSkgABFESmgumQJns7mQLiALq4cUAa1Ohf4cl91aD10OaAEBqJ90eLzebACuQb-DQSp2hFP+3Pl6LRJJ5MpHtlzTZ85QVN89QuTA5CAk9QDPI4fyuP9SQpJ4qQfEDMFVNF31FBCLyvW5jSQU1zUwp9sIggt9WgiQ2DgwkDkQojiVQwCKNArV13gD94K-Fjf1uEsywrKtOKo9cUi3EAlhWU4ZJyAE9CgE4ZMeBIECOS4dFyDI0FxIA)**
2. A **Submission link detected** dialog appears. Choose **Open in a new project**. This happens every time, even on a browser that has never run ENE, because ENE always has an empty project of its own open.
3. Confirm the **Project pulldown** reads ``ITS-2300-LAB-NAT-NMAP`` and the **Advanced** badge is red.

The starter provides:
- ``Cloud1``, ``R1``, ``PC1``, and ``PC2`` on the canvas with the hostnames the IP Grid uses
- A three-legged router with ``eth0`` on the WAN, ``eth1`` on LAN1, and ``eth2`` on LAN2, already wired to the cloud and to both clients
- The cloud on the **Ohio University** ISP, still carrying its stock gateway address

The starter deliberately leaves for you:
- Every IP address, mask, default route, DHCP pool, and NAT rule
- All three router NICs administratively **down**
- Both clients unaddressed, so ``dhclient`` is still yours to run
- Everything the Task 4 network update adds

# Task 1 - Design

### Lab Network Conventions (aka Local Best Practices)
These conventions MUST be used for IP address assignment. These conventions will be in effect for all assignments for the entire semester.
- A. Default Gateway (Router) will use the last usable address in the IP Network
- B. All other static assigned IPs (including other routers that are not the default gateway) start at the beginning of the range
- C. DHCP pools between the statically addressed clients and the Default Gateway
- D. Unless stated otherwise, use the following DNS Name servers: 132.235.132.73, 132.235.132.79

> [!NOTE]
> **Usable** means every address in the network except the network address (all host bits 0) and the broadcast address (all host bits 1). ENE will not put either one on an interface or at either end of a DHCP pool. Two prefix lengths have neither, and ENE accepts every address in them with a warning: a **/31** holds two usable addresses for a point-to-point link between exactly two devices (RFC 3021), and a **/32** is a single-address host route (RFC 4632) with no neighbors on its link.

**HINT:** Think about the "goto" subnet sizes talked about in lecture. Don't overcomplicate the process.

 1. Complete the following IP grid with the following policy.
    - Access https://www.its.ohio.edu/randonet and generate a **SINGLE (as in ONE)** random **PRIVATE** network number
    - Use a /16 mask for the random network
    - Use that network for interior networks
    - Split the network provided into at least two networks
    - LAN1 100 Hosts + 50 additional (for growth)
    - LAN2 250 Hosts + 50 additional (for growth)
    - Follow all other course conventions for Gateway selection and DHCP Pool locations listed above.
    - Leave room at the **low end of LAN1** for statically addressed hosts. Task 5 puts a web server there, and a forwarded service needs an address that never changes.
    - **HINT:** Think about the "goto" subnet sizes talked about in lecture. Don't overcomplicate the process.

| Name           | Interface     | Address/Mask     |
|----------------|---------------|------------------|
|WAN Network     |               | 132.235.205.0/25 |
|LAN1 Network    ||
|LAN2 Network    ||
||
|**WAN**
|R1              |eth0           |132.235.205.**X**/25
|Cloud1 (WAN Gateway)  |e0       |132.235.205.**Y**
||
|**LAN1 Network**      ||
|DHCP Pool Start       ||
|DHCP Pool Stop        ||
|R1 (LAN1 Gateway)     |eth1|
||
|**LAN2 Network**      ||
|DHCP Pool Start       ||
|DHCP Pool Stop        ||
|R1 (LAN2 Gateway)     |eth2|

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 1 - Task 1 - Network IP Grid Report Question:** Into the LMS quiz paste the Pre-Lab IP Grid.

## Network Diagram and Configuration Plan

![](./images/ene-nat-topology.png)

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 2 - Task 1 - Network Diagram Report Question:** Provide exported pre-lab diagram PNG file to the LMS quiz.

2. Using previous plans **as a template**, create a **new** configuration plan using information from the IP Grid and Network Diagram that configures the cloud, the R1 interfaces, the default route, and both DHCP pools. Use the table below.

|Where in ENE | Setting | Planned value
|-----|---------------|------
|Cloud1 → Configure ISP → ISP | ISP | Ohio University
|Cloud1 → Configure ISP → ISP | Gateway IP / CIDR (cloud's e0) |
|Cloud1 → Configure ISP → ISP | DNS servers (comma list) |
|R1 → Interfaces → eth0 | IP / CIDR |
|R1 → Interfaces → eth1 | IP / CIDR |
|R1 → Interfaces → eth2 | IP / CIDR |
|R1 → Routing → Static Routes | Destination CIDR |
|R1 → Routing → Static Routes | Next-hop IP |
|R1 → Services → DHCPv4 server, pool on eth1 | Subnet (CIDR) |
|R1 → Services → DHCPv4 server, pool on eth1 | Default gateway offered |
|R1 → Services → DHCPv4 server, pool on eth1 | DNS server offered |
|R1 → Services → DHCPv4 server, pool on eth1 | Pool start IP |
|R1 → Services → DHCPv4 server, pool on eth1 | Pool end IP |
|R1 → Services → DHCPv4 server, pool on eth2 | Subnet (CIDR) |
|R1 → Services → DHCPv4 server, pool on eth2 | Default gateway offered |
|R1 → Services → DHCPv4 server, pool on eth2 | DNS server offered |
|R1 → Services → DHCPv4 server, pool on eth2 | Pool start IP |
|R1 → Services → DHCPv4 server, pool on eth2 | Pool end IP |

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 3 - Task 2 - Configuration Plan Report Question:** Into the LMS quiz paste the entire plan exactly as you will enter it into ENE, with your real addresses substituted for all of the `<>` placeholders and every blank filled in.

# Task 2 - Deploy the Network

3. Open the **ENE Starting Point** from the Pre-Lab if it is not already loaded. The **Project pulldown** should read ``ITS-2300-LAB-NAT-NMAP``, and the canvas should match the Network Diagram above.

4. Apply the configuration plan developed in the pre-lab. Remember that each router interface has to be switched **UP** with its NIC toggle, and that every modal needs **Apply**. **Do not configure any NAT yet** - that is Task 3.

5. On R1, open the **Diagnostics** console at the bottom of the router modal and run `ping 8.8.8.8` to a reliable outside IP address. Confirm the ping ends with its packet-loss and round-trip time summary, and keep the whole console output including the ``R1>`` prompt.

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 4 - Task 2 - Router Ping Report Question:** Into the LMS quiz paste the command and every line of output from the ping in step 5. What does a successful ping to 8.8.8.8 prove about your configuration that a successful ping to the WAN gateway alone does not?

6. Double-click PC1 and PC2 to open their shells.

7. Using skills and commands learned from the previous lab, confirm that both clients obtain a DHCP IP.

8. From both client shells, run the following commands:<br>
    a. See stats about the IP just obtained using `show ip`
    b. Ping the local gateway using `ping <LAN_GATEWAY_IP> -c 4`<br>
    c. Ping a reliable IP with `ping 8.8.8.8 -c 4`

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 5 - Task 2 - Client Ping Report Question:** Into the LMS quiz paste the command and every line of output for all three commands in step 8. Which of the two pings worked, and what is it about the client source address that explains the difference?

```diff
@@ Students should **at least** be to this point by their Thursday lab session @@
```
![](./images/Pre-Lab-Deliverable.png)

# Task 3 - Network Address Translation

9. Start a packet capture on the connection between R1 and the WAN cloud. Right-click that wire and choose **Sniff**. Type ``icmp`` in the filter box at the top left; the border turns green when the filter parses.

10. Ping a reliable IP address from PC1 with `ping 8.8.8.8 -c 4`. The ping fails, and the capture window stays **empty**. Read the error the shell prints: ENE's path validator names the router and the interface, and refuses to put a packet with a private source address onto the wire toward the Internet. Keep the whole shell output.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 6 - Task 3 - Pre-NAT Report Question:** Into the LMS quiz paste the command and every line of output from the failed ping in step 10, and state what the capture window showed while it ran. What source IPv4 address would have been leaving `eth0` on these packets, why does the router refuse to forward them, and why could a reply from the Internet never find its way back to that source address?

11. Configure source NAT on R1. Open **R1 → NAT** and set:

    **Note:** the address and mask used must encompass BOTH subnets, so this is the whole **\<RandoNet>**/16.

    ```
    Enable NAT (masquerade):  checked
    NAT outbound traffic on:  eth0
    Internal networks to NAT: <RandoNet>/16     (+ Add internal network)
    ```

    Click **Apply**.

12. Start a second packet capture, so that two are running:<br>
    a. R1 and the WAN cloud (still open from step 9)<br>
    b. R1 ``eth1`` and PC1<br>

13. Ping a reliable IP address from PC1 again with `ping 8.8.8.8 -c 4`. This time it works. While it runs, open **R1 → Diagnostics** and run `show ip nat translations`. Confirm the masquerade rule is listed with its outbound interface and source network, and keep the whole console output including the ``R1>`` prompt.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 7 - Task 3 - NAT Translations Report Question:** Into the LMS quiz paste the command and every line of output from the `show ip nat translations` command in step 13. Which outbound interface is the masquerade rule bound to, and what source address range is it matching?

14. Compare the two captures. In each window, find an Echo request and its matching Echo reply and read the **Src IP** and **Dst IP** columns. On the NAT'd legs the **Info** column also carries a colored `pre → post` badge showing the rewrite; hover it for an explanation. Use the **Copy** button in each capture window to copy the rows you need, labeling each set with the capture it came from.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 8 - Task 3 - Post-NAT Packet Capture Report Question:** Into the LMS quiz paste the rows you copied in step 14 for all four packets. What is the source IPv4 address of the Echo request on the PC1 side of the router, and what is the source IPv4 address of that same Echo request on the WAN side?

# Task 4 - Network Update!

15. Update your project to reflect the network diagram shown below.

    ![](./images/ene-nat-topology-2.png)

    - Drag two **Switches** onto the canvas for LAN1 and LAN2. Right-click the existing ``R1 eth1`` and ``R1 eth2`` wires and delete them, then re-wire each router LAN interface to port ``1`` of its switch and move each client onto port ``2``.
    - Drag a **Server** into LAN1 and wire it to ``Switch1`` port ``3``. This is the web server Task 5 publishes.
    - Drag a **Client** into LAN2 and wire it to ``Switch2`` port ``3``. It should name itself ``PC3``.
    - Drag a third **Switch** into the WAN. Delete the ``Cloud1`` to ``R1 eth0`` wire, then wire ``Cloud1 e0``, ``R1 eth0``, and a new **Client** to it. Right-click that client and rename it ``gHost``. This is a host out on the ISP, the same role the real gHost plays.

16. Address the new devices.
    - ``PC3`` uses DHCP, the same way PC1 and PC2 did.
    - ``Server1`` gets a **static** address from the reserved low end of LAN1, because Task 5 forwards a public port to it and that address cannot move. At the Server1 shell:

    ```
    ip <LAN1 static address>/<LAN1 mask> <LAN1 gateway>
    ip dns 132.235.132.73
    ```

    - ``gHost`` gets a **static** address on the WAN network: the first usable address from your IP Grid's WAN network, with the WAN gateway. If that address is your own 132.235.205.**X**, use the next one up. At the gHost shell:

    ```
    ip 132.235.205.<first usable>/25 132.235.205.<Y>
    ip dns 132.235.132.73
    ```

    **Note:** on either host the Linux commands work too, in two steps: ``ip addr add <address>/<mask> dev e0`` sets the address, then ``ip route add default via <gateway>`` sets the default gateway. Either way, ``ip route`` shows the gateway on the ``0.0.0.0`` line flagged ``UG``.

17. Confirm the new devices work. ``PC3`` and ``Server1`` should both `ping 8.8.8.8 -c 4` successfully. From ``gHost``, `ping 132.235.205.<X> -c 4` should reach R1's WAN interface.

# Task 5 - NAT Forwarding

18. On R1, configure inbound port forwarding for HTTP. Open **R1 → NAT**, scroll to **Port forwarding / redirection (inbound DNAT)**, and click **+ Add port forward**. Each rule is one row, read left to right as *protocol, external interface, external port* ``->`` *internal IP* ``:`` *internal port*. Fill it in as:

    ```
    TCP   eth0   8080  ->  <Server1 static address> : 80
    ```

    Click **Apply**. Because the external port (8080) and the internal port (80) differ, this is a port *redirection* rather than a straight forward.

19. From the ``gHost`` shell, open the built-in browser and request the router's public address on port 8080.

    **Note:** X is R1's WAN IP address.

    ```
    quack http://132.235.205.<X>:8080
    ```

    Verify the page comes back from ``Server1``. Take a screenshot of the browser window with the operating system's screenshot tool (not with a phone!), with the full URL including the `:8080` port visible in the address bar.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 9 - Task 5 - NAT Port Forwarding Report Question:** Into the LMS quiz attach the screenshot you took in step 19. Why does the browser have to ask for port 8080 when the web server on Server1 is listening on port 80?

20. From the ``gHost`` shell, try to reach the server's private address directly with `curl http://<Server1 static address>`. It fails.

21. On ``Server1`` start a `ping 8.8.8.8 -t` and let it run. Then open **R1 → Diagnostics** and run:

    ```
    show ip nat translations
    show ip route
    ```

    Confirm the translation output shows the ``Server1`` private address being translated to your 132.235.205.**X** WAN address, and that the port-forward entry is listed alongside the masquerade rule.

22. Stop the ``Server1`` ping with ``Ctrl-C``.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 10 - Task 5 - NAT Rules and Translations Report Question:** Into the LMS quiz paste the command and every line of output for both commands in step 21, plus the result of the failed `curl` from step 20. Which part of the output shows the live translations rather than the configured rules, and why does the private address refuse the connection in step 20 when port 8080 on the public address works?

# Task 6 - Network Discovery

ENE has no Nmap or Zenmap. This task performs the same discovery by hand, which is exactly the work those tools automate: find which hosts on a network are up, then find which services each one answers.

23. Discover the hosts on LAN2 from ``PC3``. Ping each address in the LAN2 range that your IP Grid says should be in use (the gateway, the DHCP pool addresses, and PC3's own address), then read the neighbor cache.

    ```
    ping <each LAN2 address> -c 2
    arp -a
    ```

24. Confirm the discovery at layer 2. Open **R1 → Diagnostics** and run the two commands below. The CAM table fills in only as frames actually cross each switch, so it lists exactly the stations that have spoken.

    ```
    show arp
    show mac address-table
    ```

25. Repeat the sweep against an address range where nothing is listening, such as `10.101.8.0/27`. Ping two or three addresses inside it from ``PC3`` and record what comes back.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 11 - Task 6 - LAN Discovery Report Question:** Into the LMS quiz paste the `arp -a` output from step 23, both command outputs from step 24, and the results of the sweep in step 25. How many hosts did each sweep find up, and what does the MAC address table tell you about a host that the ping sweep alone does not?

26. Probe services rather than hosts. Pick an Internet destination from the toolbar **Destinations** button and, from ``PC3``, find out which services it answers. Each destination advertises only some of `http`, `dns`, and `ssh`, and a connection to a service it does not advertise is refused.

    ```
    dig <destination hostname>
    curl http://<destination hostname>
    ssh <destination hostname>
    ```

**Hint:** the **Destinations** button in the toolbar lists every reachable host and the services each one offers. Use it to check your results after you probe, not before.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 12 - Task 6 - Service Discovery Report Question:** Into the LMS quiz paste the command and every line of output for all three commands in step 26. Which IPv4 address did `dig` resolve for the host, which of the three services answered and which refused, and what do the answering services tell you about what this host is used for?

## As-Built
### Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 13 - As-Built - Network IP Grid Report Question:** Finalize the IP Grid you drafted in the pre-lab. Create a table/chart (in Excel or Google Sheets) similar to the chart below, expanding the IP Grid to show the addresses actually used by each device during the lab. Copy the completed table into the LMS quiz.

|Name |Interface| Address/Mask|
|---  |--- |--------|
|WAN Network ||132.235.205.0/25
|LAN1 Network ||
|LAN2 Network ||
||
|**WAN**
|R1|eth0|132.235.205.**X**/25
|Cloud1 (WAN Gateway) |e0|
|gHost|e0|
||
|**LAN1 Network**
|R1 (LAN1 Gateway) |eth1|
|Server1 (static)|e0||
|DHCP Pool Start ||
|PC1|e0||
|DHCP Pool Stop ||
||
|**LAN2 Network**
|R1 (LAN2 Gateway) |eth2|
|DHCP Pool Start ||
|PC2|e0||
|PC3|e0||
|DHCP Pool Stop ||

> **Lab Question 14 - As-Built - Network Diagram Report Question:** Finalize the diagram you drafted in the pre-lab. Using information from Draw.IO from lecture/lab/YouTube, develop a network diagram of this project **when complete**. It will include:
> - Use shapes from ITS scratchpad
> - Turn in as a PNG file
> - Please interface names on the diagram in the appropriate places
> - Place IPv4 IPs on the diagram for all objects with the appropriate interface name
> - Add a colored background to denote networks and add network numbers with a mask to the colored squares
> - Inside colored network boxes show network numbers, DHCP range(s)
>
> The finished diagram must match the Task 4 network update, including gHost and all three switches. Export the drawing as a PNG file and upload it to the LMS quiz.

> **Lab Question 15 - As-Built - R1 Configuration Report Question:** The plan you turned in for Lab Question 3 was the *plan*. This question asks for the **as-built**, meaning the configuration the router is actually running now that the lab works. Turn in two items: the finalized plan table with every value corrected to what R1 and Cloud1 are actually carrying plus both NAT rules, and the submission URL from **☰ → Generate URL/State → URL** pasted into the LMS quiz as text.
