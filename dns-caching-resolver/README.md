# Domain Name Service (DNS)

## Goals
- Set up a caching DNS server and point clients at it with DHCP
- Learn DNS diagnostic tools
- Watch a name become an address, and watch a cache make the second lookup free
- Provide answers for all **Lab Report Questions** into the LMS

## Resources
- **ENE (ECT Network Emulator)** - https://www.its.ohio.edu/ene
- ENE in-app help: **☰ → Help** for the quick reference, **☰ → More ▸ → Docs** for the full guide
- Read section 2.1 "Overview" in RFC 1035: <https://tools.ietf.org/html/rfc1035>
- Watch Class videos and [ECT Tech Nuggets](https://www.youtube.com/playlist?list=PLEA5GnkCPRTlvN_eyR99jOSsBCaV6khRS):
    - [ECT Tech Nugget - N0.4 - Basic Diag Tools 4 - Dig and Nslookup](https://youtu.be/gD-Tk1Bk7x0?si=4ct9Nu1WUrP8ne7m)
    - [ECT Tech Nugget - N0.6 - Basic Diag Tools 6 - NIC Config](https://www.youtube.com/watch?v=Vu1CeJIXMnk)
- Tools from Previous labs
- ``nslookup`` and ``dig`` command line tools
- Draw.io source for the diagram below - [ene-dns-topology.drawio](./images/ene-dns-topology.drawio)

## Network Diagram

![](./images/ene-dns-topology.png)

**Note on the resolver.** In the GNS3 version of this lab the router itself ran the caching resolver. ENE routers have no DNS forwarding service, so the role belongs to a dedicated **DNS server** device, ``DNS1``, sitting on the Front Office segment. That is closer to how most networks actually deploy a resolver, and everything else about the lab is unchanged: clients learn the resolver's address from DHCP, and the resolver forwards what it does not know.

## Working in ENE
- ENE autosaves the active project into the browser it is running in. Use the **same browser on the same machine** for the whole lab, and do not clear site data.
- Devices drag onto the canvas from the **Templates** panel on the left. Wire two devices by clicking a port dot on one device and then a port dot on the other.
- **Double-click a router** for its configuration modal, **double-click a client or server** for its Linux-style shell. Right-click the DNS server for **Edit DNS records**.
- Every change made in a device modal only takes effect after **Apply**.
- Back the work up regularly: **☰ → Generate URL/State → State Code**.

## Pre-Lab - ENE Starting Point
Start from the project below. It arrives with the devices placed, named, and wired, **Advanced** mode already on, and **nothing configured**.

1. Open the starter: **[ENE Starting Point - ITS-2300-LAB-DNS](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMARAexSQEsEACAOVTWoGU0AnMCgYw3gHcBneukwBJACpMAtNADMABjmSAMgEEAQpKK0m2EABd+maHOgA2SXIAcF02IWQALJchyAjADoz0AFq69JAAcSHBIAcwBPKFAIGHhOJAQwJENIYABfOJIAVwQ9NhTQThwKNFyoAFZ4fjYwNihXeFZsvNYoOBAAMwpWNF4kHBx6qt4KPU4ACygZOJCsgBM2+AAvEgQMSAaQfgQUIZA5hBToDP20Dm4UgG1QCgXIU7AAfVckNzkOpGg-cID1kCLsgt4AAPKAOUxyeCRSAQ+DjEj8PTIYT3ADCszmrl0nFWXVCUTSGRudwejxkAE5oJZXOTyjJvr9ME0si1dKDHLCQNDoA5ISB4YjkX8AEpYzIIPFREBUFofC5StB6cZyAnwRXjLGpE7qr5awlE6UkuZnR5ITjQNCmCEdBl-fgjMaTEFtYxQqaWPkCpEMTBMB0TMX-XEUfF62DEzDGp5ID4OTHlADstsw9tGEzZUATCjdkBkHrhCO9KJAfrT4y+4slYYj9yjjypMiQaHwDiT8D0Pz+RRKZWdG2zXIqvILgp99wACqjAziJSGpeROJhytBIOUHC45JAAKLOEzbgBi2OCJFa9wCWVYARwGEJ4cNkZNHQcLwhcxV7c7KZqdT7PL50LXT1CyFYhtGnYNQ1ABclxXNcNxhcoXHXUwKyDEJTxAc9L2vXQAGsqCNQ5dB6HFWDmK4AF1bxrUk5ExDoIWgclk3ubtSj0DNc3zQdV2HflgLHEBJ3pSs51SEBoPuZdePghN9w2GQYXA9DMCwq8bwNW4HyeOZyQ6SwZE4BNmI-RlWOKdjOJQ-8hyA0di0nVCZyrKCzRgmT7HsGQVxkFQjxUs8L3UkBqPvWsTXKcoXjkZcHBY-4LN7EB2QTbiAL4r0QInVE4tEyCJLcqTYPXewiBUXNUUgdR-JPVSgpwwkKNwKhcKuGilEDJApSjLg0BEI0TWi1x3k+XQglYDj7jQFUTkIcSeu4frtLJSlqVpETMJPSaQHVGbNJJJRUK6+azl6pbwqeCkqRpOkxq2zB1SxWbutOxaBujc1LWtO6JswJ79swJQNuO0AFr6976wMpsWzbTbfqmmb4Dm0HXvB5azQtK13h+7avlCrT7iUXKQBBh4zohp8Xzo984e26aQqRl7zjRi7TU+rGbXgcbtvpfGDvKXRSbB87aPoxiTNph7EZAZGybe9H2e+rn7vuOK+cB0xBaZ8nlqutbbuV+GdqVPHGZO5mRbrGMkDjVxExxv6QoBwnYaF1HLZNXT9MM4yHYRhmZe1+XWet237cN3GnbvAmQCUSwtfNnXWci6LYr9nbpdl4WIdD+NYe5zBebSJqQBWNZKPbNBgQMKBLhLpA5iSBBuDuPRWCyNBCSAA)**
2. A **Submission link detected** dialog appears. Choose **Open in a new project**.
3. Confirm the **Project pulldown** reads ``ITS-2300-LAB-DNS`` and the **Advanced** badge is red.

The starter provides:
- ``Cloud1``, ``R1``, ``Switch1``, ``Switch2``, ``PC1``, ``PC3``, ``DNS1`` on Front Office and ``PC2``, ``PC4`` on Guest Wi-Fi
- Every wire in the Network Diagram
- The cloud on the **Ohio University** ISP, still carrying its stock gateway address

The starter deliberately leaves for you:
- Every IP address, mask, default route, NAT rule, and both DHCP pools
- All three router NICs administratively **down**
- The whole DNS server configuration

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

1. Using the network diagram above, complete the following IP grid, using the following conventions.
    - Access https://www.its.ohio.edu/randonet and generate a **SINGLE (as in ONE)** random **PRIVATE** network number
    - Use a /18 mask for the random network
    - Use that network for interior networks
    - Split the network provided into at least two networks
    - Front Office Network 50 Hosts + 50 additional (for growth)
    - Guest Wi-Fi Network 500 Hosts + 50 additional (for growth)
    - Network sizes must be minimized (i.e., don't use a /25 if a /26 will do)
    - ``DNS1`` is statically addressed, so leave room for it at the low end of Front Office per convention B
    - **HINT:** Think about the "goto" subnet sizes talked about in lecture. Don't overcomplicate the process.

## Resources

| Name           | Interface        | Address/Mask     |
|----------------|---------------   |------------------|
| WAN Network || 132.235.205.0/25 |
| Internal Networks | | \<RandoNet Network> |

## IP Grid

| Name           | Interface     | Address/Mask     |
|----------------|---------------|------------------|
| **WAN** | |
| R1             | eth0 |132.235.205.**X**/25
| Cloud1 (WAN Gateway)  | e0 |132.235.205.**Y**
||
| **Front Office Network** ||
| DNS1 (static)          | e0 |
| DHCP Pool Start        ||
| PC1                    | e0 |
| PC3                    | e0 |
| DHCP Pool Stop         ||
| R1 (Front Office Gateway)  | eth1 |
| |
| **Guest Wi-Fi Network**       ||
| DHCP Pool Start        ||
| PC2                    | e0 |
| PC4                    | e0 |
| DHCP Pool Stop         ||
| R1 (Guest Wi-Fi Gateway)  | eth2 |

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 1 - Task 1 - Network IP Grid Report Question:** Into the LMS quiz paste the Pre-Lab IP Grid.

2. Using Draw.IO information from lecture/lab/YouTube, draft your own version of the network diagram above, using the planned values from your IP Grid. It will include:
    - Use shapes from ITS scratchpad
    - Place interface names on the diagram in the appropriate places (``eth0``, ``eth1``, ``eth2``, the switch port numbers, and the ``e0`` port on each host)
    - Place the planned IPv4 IPs on the diagram for all objects with the appropriate interface name
    - Add a colored background to denote networks and add network numbers with a mask to the colored squares
    - Inside colored network boxes show network numbers, DHCP range(s)
    - Export the finished drawing as a PNG file

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 2 - Task 1 - Network Diagram Report Question:** Provide exported pre-lab diagram PNG file to the LMS quiz.

## Build a Configuration Plan

3. Using previous plans **as templates**, create a **new** configuration plan using information from the IP Grid and Network Diagram that configures the cloud, the R1 NICs, the default route, NAT, and both DHCP pools. At this stage both pools hand out **132.235.132.73** and **132.235.132.79** as their DNS servers. Task 3 changes that.

### Lab Report Questions (Pre-Lab)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 3 - Task 1 - Configuration Plan Report Question:** Into the LMS quiz paste the entire plan exactly as you will enter it into ENE, with your real addresses substituted for all of the `<>` placeholders.

# Task 2 - Deploy the Network

4. Open the **ENE Starting Point** from the Pre-Lab if it is not already loaded. The **Project pulldown** should read ``ITS-2300-LAB-DNS``.

5. Apply the configuration plan developed in the pre-lab. Remember that each interface has to be switched **UP** with its NIC toggle, and that every modal needs **Apply**.

6. Double-click PC1 and PC2 to open their shells.

7. Using skills and commands learned from the previous lab, confirm that both clients obtain DHCP IPs with `dhclient` and `show ip`.

8. From both client shells, ping and traceroute a reliable address successfully. On PC1 (Front Office) and on PC2 (Guest Wi-Fi), run:

    ```
    ping 8.8.8.8 -c 4
    traceroute 8.8.8.8
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 4 - Task 2 - Client Traceroute Report Question:** Into the LMS quiz paste the command and every line of output for both traceroutes in step 8. Each paste must show the client prompt and every hop line, from the first hop through the hop that reaches 8.8.8.8. Which address is hop 1 in each traceroute, and how do the two hop 1 addresses show that each client is using the gateway of its own network?

## Pre-Lab Deliverable
- IP Grid
- Configuration plan
- Diagram
- Deployed Network

```diff
@@ Students should **at least** be to this point by their Thursday lab session @@
```
![](./images/Pre-Lab-Deliverable.png)

# Task 3 - Caching DNS server

9. Confirm that PC3 and PC4 also obtain addresses and can reach the outside world. Run `dhclient` then `ping 8.8.8.8 -c 4` on each.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 5 - Task 3 - Client Ping to a Reliable Address Report Question:** Into the LMS quiz paste the command and every line of output for both pings in step 9, including the packet-loss and round-trip time summary at the end of each. Which value handed out by the DHCP server made these pings possible, and why does a successful ping to 8.8.8.8 still prove nothing about whether DNS is working?

10. Give ``DNS1`` its static address. Double-click DNS1 to open its shell and configure it from the reserved low end of the Front Office network.

    ```
    ip <DNS1 address>/<Front Office mask> <Front Office gateway>
    ```

    **Note:** the Linux commands work too, in two steps: ``ip addr add <DNS1 address>/<Front Office mask> dev e0`` sets the address, then ``ip route add default via <Front Office gateway>`` sets the default gateway. Either way, ``ip route`` shows the gateway on the ``0.0.0.0`` line flagged ``UG``.

11. Configure the resolver itself. Right-click **DNS1 → Edit DNS records**. In the **Forwarders** section set the two upstream servers, which is what makes this a *forwarding* cache rather than an authoritative-only server:

    ```
    Primary:   132.235.132.73
    Secondary: 132.235.132.79
    ```

    Click **Apply**.

12. Test the resolver from both networks. On **PC3** (Front Office) and **PC4** (Guest Wi-Fi), aim a query directly at DNS1 rather than at whatever the client is currently using. Watch the canvas while it runs: the query goes to DNS1, DNS1 forwards it to the cloud, and the answer walks back the same way.

    ```
    dig google.com @<DNS1 address>
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 6 - Task 3 - Caching DNS Server Report Question:** Into the LMS quiz paste the command and every line of output for both queries in step 12. The `SERVER:` line of each answer must show your DNS1 address, not 132.235.132.73 or 132.235.132.79. Describe the path the query took across the canvas, and explain what DNS1 had to do before it could answer.

13. Update both DHCP pools to hand out the new caching DNS server. Open **R1 → Services → DHCPv4 server**, and in each pool replace the **DNS server offered** value of 132.235.132.73 with the DNS1 address, clearing the **Secondary DNS** field. Click **Apply**.

14. Make the clients pick up the change. On PC1, PC2, PC3, and PC4 run:

    ```
    dhclient -r
    dhclient
    cat /etc/resolv.conf
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 7 - Task 3 - DHCP Supplied DNS Server Report Question:** Into the LMS quiz paste the `cat /etc/resolv.conf` output from step 14 for one Front Office client and one Guest Wi-Fi client. Each must list your DNS1 address as the only nameserver, with 132.235.132.73 and 132.235.132.79 no longer present. Both clients now report the *same* resolver even though they sit on different networks. Explain how a Guest Wi-Fi client reaches a resolver that lives on Front Office.

# Task 4 - Name Resolution from the Clients

15. Use `nslookup` on **PC3** to test the configuration. Success looks like DNS1 answering rather than an upstream server.

    ```
    nslookup google.com
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 8 - Task 4 - Front Office Name Resolution Report Question:** Into the LMS quiz paste the command and every line of output for the nslookup in step 15. The server line must show the DNS1 address rather than 132.235.132.73 or 132.235.132.79. Which address answered the query, and which address came back for google.com?

16. On **PC4** (Guest Wi-Fi), confirm the same thing with `dig`, then override the resolver by hand and watch the difference.

    ```
    dig google.com
    ip dns 132.235.132.73
    dig google.com
    ip dns <DNS1 address>
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 9 - Task 4 - Guest Wi-Fi Name Resolution Report Question:** Into the LMS quiz paste the command and every line of output for both `dig` commands in step 16. What address does each report on its `SERVER:` line, what changed on the canvas between the two lookups, and what TTL does dig report for the record?

# Task 5 - Investigating DNS

17. Right-click the link between **R1 eth1** and **Switch1** and choose **Sniff**. Type ``dns`` in the filter box; the border turns green when the filter parses.

18. From **PC3**, look up a domain of your choosing from the toolbar **Destinations** list, then look it up a second time.

    ```
    dig <domain you picked>
    dig <domain you picked>
    ```

19. Read the second answer carefully. It comes back marked as cached, with a TTL counting down, and **no packets appear in the capture** for it. Then flush the cache and try once more.

    ```
    dnsflush
    dig <domain you picked>
    ```

20. Use the **Copy** button in the capture window to keep the rows, then close the capture.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 10 - Task 5 - Chosen Domain Lookup Report Question:** Into the LMS quiz paste the command and every line of output from all three `dig` commands in steps 18 and 19, so that the domain you picked, the answering server, and the address returned are visible. Which domain did you pick, and how did the output of the second lookup differ from the first?

> **Lab Question 11 - Task 5 - DNS Packet Capture Report Question:** Into the LMS quiz paste the capture rows you kept in step 20. Identify the query row and the answer row for the first lookup, giving the source address, destination address, protocol, and port of each. Then explain why the second lookup in step 18 produced no rows at all, and why the lookup after `dnsflush` produced them again.

# Task 6 - Authoritative Records and Cache Behavior

A forwarding cache answers for names it does not own. A DNS server can also be **authoritative**, meaning it owns a zone and answers from its own records without asking anyone.

21. Right-click **DNS1 → Edit DNS records**. Under **Authoritative zones (SOA)** add a zone for your own lab domain, then under **A records** add two records inside it, pointing at hosts that exist on your network.

    ```
    Zone name:   lab.local
    Primary NS:  dns1.lab.local
    Admin email: admin@lab.local

    A record:  pc3   ->  <PC3 address>   TTL 300
    A record:  pc4   ->  <PC4 address>   TTL 300
    ```

    Click **Apply**.

22. From **PC1**, resolve both of your new names and then ping one of them by name.

    ```
    dig pc3.lab.local
    dig pc4.lab.local
    ping pc4.lab.local -c 4
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 12 - Task 6 - Authoritative Zone Report Question:** Into the LMS quiz paste the command and every line of output for both `dig` commands and the ping in step 22. Which server answered, what address came back for each name, and how does this answer differ in origin from the `google.com` answer in Task 4? Watch the canvas during each lookup and describe how the animation differs between a name DNS1 owns and a name it has to forward.

23. Compare TTL behaviour between a record you own and one you forwarded. On **PC1**, run each of these twice in a row.

    ```
    dig pc3.lab.local
    dig pc3.lab.local
    dig google.com
    dig google.com
    ```

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 13 - Task 6 - TTL and Caching Report Question:** Into the LMS quiz paste the command and every line of output for all four commands in step 23. What TTL does each name carry, which of the second lookups reported a cached answer, and what would happen to a client's ability to reach `pc4.lab.local` if you changed that record's address while a client still held the old answer in cache?

## As-Built
### Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 14 - As-Built - Network IP Grid Report Question:** Finalize the IP Grid you drafted in the pre-lab. Create a table/chart (in Excel or Google Sheets) similar to the chart below, expanding the IP Grid to show the addresses actually used by each device during the lab. Copy the completed table into the LMS quiz.

| Name           | Interface     | Address/Mask     |
|----------------|---------------|------------------|
| WAN Network    ||132.235.205.0/25 |
| RandoNet Allocation (/18) ||
| Front Office Network   ||
| Guest Wi-Fi Network    ||
||
| **WAN** ||
| R1             |eth0|132.235.205.**X**/25
| Cloud1 (WAN Gateway)  |e0|132.235.205.**Y**
||
| **Front Office Network** ||
| DNS1 (static)          |e0|
| DHCP Pool Start        ||
| PC1                    |e0|
| PC3                    |e0|
| DHCP Pool Stop         ||
| R1 (Front Office Gateway)  |eth1|
| |
| **Guest Wi-Fi Network**       ||
| DHCP Pool Start        ||
| PC2                    |e0|
| PC4                    |e0|
| DHCP Pool Stop         ||
| R1 (Guest Wi-Fi Gateway)  |eth2|

> **Lab Question 15 - As-Built - Network Diagram Report Question:** Finalize the diagram you drafted in the pre-lab. Using information from Draw.IO from lecture/lab/YouTube, develop a network diagram of this project **when complete**. It will include:
> - Use shapes from ITS scratchpad
> - Turn in as a PNG file
> - Please interface names on the diagram in the appropriate places
> - Place IPv4 IPs on the diagram for all objects with the appropriate interface name
> - Add a colored background to denote networks and add network numbers with a mask to the colored squares
> - Inside colored network boxes show network numbers, DHCP range(s)
>
> Every address on the finished diagram must match your As-Built IP Grid, including the DNS1 address the clients now receive from DHCP. Export the drawing as a PNG file and upload it to the LMS quiz.

> **Lab Question 16 - As-Built - Configuration Report Question:** The plan you turned in for Lab Question 3 was the *plan*. This question asks for the **as-built**, meaning the configuration the network is actually running now that the lab works. Turn in two items: the finalized plan with every value corrected, including the DNS1 forwarders, zone, and A records, and the submission URL from **☰ → Generate URL/State → URL** pasted into the LMS quiz as text.
