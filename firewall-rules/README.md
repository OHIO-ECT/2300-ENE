# Firewalls

## Goals
- Continued experience with networks and routing
- Experience with a stateful, interface-based, first-match firewall
- Understand the relationship between a security policy and its implementation
- Provide answers for all **Lab Report Questions** into the LMS

## Resources
- **ENE (ECT Network Emulator)** - https://www.its.ohio.edu/ene
- ENE in-app help: **☰ → Help** for the quick reference, **☰ → More ▸ → Docs** for the full guide
- Configuration examples from previous labs
- Draw.io source for the diagram below - [ene-firewall-topology.drawio](./images/ene-firewall-topology.drawio)

## About the firewall
ENE's **Firewall** device is a router that also carries an ordered, per-interface rule table. Every rule is *first match wins*, the table is evaluated per interface, and anything that matches no rule falls through to the **default policy**, which starts at **deny**. A freshly added interface therefore passes nothing until you write a rule that says otherwise. That is the whole point of the lab: the box says no by default, and you write the rules that say yes.

## Network Diagram

![](./images/ene-firewall-topology.png)

| Interface | Role | Host on this segment |
| --------- | ---- | -------------------- |
| eth0 | WAN | (public uplink) |
| eth1 | IT-Admins | ``PC1`` |
| eth2 | IT-Servers | ``Server1`` |
| eth3 | Guest-WiFi | ``PC2`` |

ENE names interfaces ``eth0`` to ``eth3`` and they cannot be renamed, so the role names live in each interface's **Description** field instead. The lab refers to them by role throughout.

## Working in ENE
- ENE autosaves the active project into the browser it is running in. Use the **same browser on the same machine** for the whole lab, and do not clear site data.
- **Double-click the firewall** to open its configuration modal: Interfaces, Services, NAT, Firewall, Routing, Tables across the top, and a collapsible **Diagnostics** console along the bottom.
- Every change made in a device modal only takes effect after **Apply**. ENE has one Apply where the GNS3 version of this lab had a Save plus a Commit.
- Back the work up regularly: **☰ → Generate URL/State → State Code**.

## Pre-Lab - ENE Starting Point
Start from the project below. Unlike the other labs, this starter is **not** empty: the IT-Admins network arrives fully working, exactly as a real management network would already exist before you touched the box.

1. Open the starter: **[ENE Starting Point - ITS-2300-LAB-Firewalls](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMAxASwCc0B3JHHAZ2xEroDlUNIQBJAFQGUAtNADMABlECAMgEEAQgNIVqtBvAAuDTtFHQAbANEAOA7p7jIAFkORRAVgB0ARmiOAWozUB7AA6ecngHMATyhQCBh4AGMkBDAkTWAAXyjPAFcENTQyBJBInBI0DKhheDossCyoOBAyNMyyKEd4ADNyKhocKtLKEjVIgAtGqP9UgBMukAAvTwQOJpA6BBRG5JBRtDASSLRNAG1QEnHOdbAAfWEAdgtmyOFHWw8g7w5ckfH4AA8oC11ReBDIL94P1PHQ1Mh0JgAMJvRyMSIzVoBUKJZIHI5rDanfC2Ub4fCiZrQR7PTCtJQdRhfSxAkAA6C2P4gEFgiEvIgAdThKQQSNCIBIGSyzSQ2xyaDU-VEKPgEv6cMgoHWdEiZBI3jUJBmmF4AmkoxQgtUCzUSE1kX56swjlE9lttoZFkYKHiAGtMAyHJ77N7paskAbBQBVbxQNRkVJoVZy4mK6OS4Qo1bINT8woEHBoI7hyPwCOZvbozApgQBw0IY35tAsVIofCVSA2+B1fBpBCjLhCsgi7aYOXS0ppMjbFgSyieMjuzg2u2z0QAemgTvUZBidDwmu1nBddAAjpHV+sQIkALqrUb9SLePjlBugdP4TPZiNoeC+PyFgU9l5y7kgB9PmGL6lKk+CzKm072nOi7LpiIqpDgagAOJmu0AIgDOUGOowowVjeZAVA007CNAPrCA4jgkfYFyJvAuF0PhhGxhhVEiBRVEXAAnIwmbxGgAAiqSrpuCA3hakDCL8TKjJ4LqCmwkKcIw744HwppkBBGFQbaNoDiAKkAKLtta2k+uIx5ni0bTKJ0ir-sgj5ZkBuY1AhOxQPsAoYs0lCloGFalggIR5m5NZ1g2Tb2RmTmQDmr5fqKP6Sn+ooiZgHSeJQOFtJEaWcIKym1F4CK2SAMTBQsQ4jmOE5TmVQU4Tsaijmo46TulDVvhOmnlY1KpqhqWoIDqPB6v5dAAATSLQmVTbQFmomiXmYCcpzQNAaBIMIzSGO8IBqE8Lx5AURSfN8tIAhYFxMiy4LsJgAAKUJ-givIkMidkuuJIC2NAkC2BYNiiP9uiQBctgwNI8J+BOmDeEJ3iZseS2HCtWLbRYVg7RcJIvGUBGVGdMDiP8xSGDdoJ3YpICMVkL2Iu9-JfZgv3-YD5gWI4kD8RDFj8dD-hEfpCNI6isBFscWIA7Y0SjBchDqIdmDHYUqZExc2ikxJ5PApTbKPVCxI8nyn2iizf0A0DkAGcDnHSDYUMpILcMixgqInrggqup+qOcJIKX8icWxoFwGKrZc1y3PcyndX2frwIQdlB9sodo2cOJ4gSRIxxpfaSn6KMYpIRtlYHGzB6nkvp7i+KEiXvi55wv7HgnZebCnYdYutm3bbtOeaWgBfi8tfu0aXSflx3afYjXWf17HTeSsSqyJ0qk8h53ZwY1jhg411jf-kPEsgJIsFIG3FebzPmd1-3ef9ImK8X1PVenNLsvy3fTcFx7UwzO5kBdi-0yB8DQHlf4BjiAgbYz5IyoiAA)**
2. A **Submission link detected** dialog appears. Choose **Open in a new project**.
3. Confirm the **Project pulldown** reads ``ITS-2300-LAB-Firewalls`` and the **Advanced** badge is red.

The starter provides:
- ``Cloud1``, ``FW1``, ``PC1`` (IT-Admins), ``Server1`` (IT-Servers), and ``PC2`` (Guest-WiFi), all wired
- **IT-Admins already built**: ``eth1`` at ``10.0.0.254/24`` and up, a DHCP pool of ``10.0.0.100`` to ``10.0.0.200``, NAT masquerade for ``10.0.0.0/24``, and one **IT-Admins Allow All** rule
- The firewall enabled with a **default policy of deny**

The starter deliberately leaves for you:
- The WAN, IT-Servers, and Guest-WiFi addressing, their DHCP pools, and their NAT entries
- ``eth0``, ``eth2``, and ``eth3`` administratively **down**
- Every rule other than the IT-Admins Allow All

# Task 1 - Design

## Lab Network Conventions
These conventions **MUST** be used for IP address assignment. They are in effect for all assignments for the entire semester.

- **A.** Default Gateway (Router) will use the **last usable address** in the IP Network.
- **B.** All other static-assigned IPs (including other routers that are not the default gateway) **start at the beginning of the range**.
- **C.** DHCP pools go **between** the statically addressed clients and the Default Gateway.
- **D.** Unless stated otherwise, use the following DNS Name servers: **132.235.132.73**, **132.235.132.79**.

> [!NOTE]
> **Usable** means every address in the network except the network address (all host bits 0) and the broadcast address (all host bits 1). ENE will not put either one on an interface or at either end of a DHCP pool. Two prefix lengths have neither, and ENE accepts every address in them with a warning: a **/31** holds two usable addresses for a point-to-point link between exactly two devices (RFC 3021), and a **/32** is a single-address host route (RFC 4632) with no neighbors on its link.

**HINT:** Think about the "goto" subnet sizes talked about in lecture. Don't overcomplicate the process.

1. **Complete the IP grid** below using the following policy:
   - Access <https://www.its.ohio.edu/randonet> and generate a random **PRIVATE** network number.
   - Use a **/24** mask for the random network. Use that network for the **interior** networks.
   - Split the random network into the **two** internal networks as follows:
     - **IT-Servers**: 25 Hosts + 10% growth (round up)
     - **Guest-WiFi**: 50 Hosts + 20% growth (round up)
   - **IT-Admins**: the management network. Its addressing is **ALREADY SET UP** as `10.0.0.254/24` with a working DHCP pool. **Keep those addresses.**
   - Network sizes must be **minimized** (do not use a /25 if a /26 will do).
   - DHCP pool sizes for all networks should be configured for the current number of hosts and growth.
   - ``Server1`` is statically addressed, so leave room for it at the low end of IT-Servers per convention **B**.

| Name                              | Interface     | Address / Mask          |
| --------------------------------- | ------------- | ----------------------- |
| **WAN Network**                   |      -        | `132.235.205.64/26`     |
| IT-Admins Network                 |      -        | `10.0.0.0/24`           |
| IT-Servers Network                |      -        |                         |
| Guest-WiFi Network                |      -        |                         |
|                                   |               |                         |
| **WAN**                           |               |                         |
| FW1 (WAN IP)                      | eth0          | `132.235.205.`**`X`**`/26` |
| Upstream Gateway (Cloud1)         | e0            | `132.235.205.126`       |
|                                   |               |                         |
| **IT-Admins Network** (Don't change) |            | `10.0.0.0/24`           |
| DHCP Pool Start                   |               | `10.0.0.100`            |
| DHCP Pool Stop                    |               | `10.0.0.200`            |
| PC1                               | e0            |                         |
| FW1 (IT-Admins Gateway)           | eth1          | `10.0.0.254`            |
|                                   |               |                         |
| **IT-Servers Network**            |               |                         |
| Server1 (static)                  | e0            |                         |
| DHCP Pool Start                   |               |                         |
| DHCP Pool Stop                    |               |                         |
| FW1 (IT-Servers Gateway)          | eth2          |                         |
|                                   |               |                         |
| **Guest-WiFi Network**            |               |                         |
| DHCP Pool Start                   |               |                         |
| PC2                               | e0            |                         |
| DHCP Pool Stop                    |               |                         |
| FW1 (Guest-WiFi Gateway)          | eth3          |                         |

- **`X`** is the WAN host IP assigned by the instructor (a static address from the start of the WAN range, per convention **B**). `132.235.205.126` is the **upstream** gateway (the last usable address of the WAN network, per convention **A**).

2. **Create a logical diagram** in Draw.IO based on the network above.

# Task 2 - Deploy the Network

3. Open the **ENE Starting Point** from the Pre-Lab if it is not already loaded, and confirm the canvas matches the Network Diagram.

4. **Label the interfaces.** Double-click **FW1 → Interfaces** and set the **Description** on each of the four interfaces to its role name: ``WAN``, ``IT-Admins``, ``IT-Servers``, ``Guest-WiFi``. Click **Apply**. From this point on the lab refers to interfaces by role.

5. **Configure interface IPs** on the same tab.
   - **WAN (eth0):** addressing **Static**, IP / CIDR ``132.235.205.X/26``, NIC **UP**
   - **IT-Admins (eth1):** leave it at ``10.0.0.254/24``, already up. **Do not change the addressing.**
   - **IT-Servers (eth2):** **Static**, the gateway address from your IP grid, NIC **UP**
   - **Guest-WiFi (eth3):** **Static**, the gateway address from your IP grid, NIC **UP**

   Click **Apply**. Then open **Routing → Static Routes**, click **Add Default Route**, and set the next hop to ``132.235.205.126``. Only the WAN side gets a gateway; the internal interfaces are directly connected and the firewall *is* their gateway. Click **Apply**.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 1 - Task 2 - Interfaces Report Question:** From **FW1 → Interfaces**, record every interface with its description, addressing mode, IP, mask, and NIC state, and paste that into the LMS quiz. Then answer: what IPv4 address and mask are assigned to each of the four interfaces (WAN, IT-Admins, IT-Servers, Guest-WiFi)?

> **Lab Question 2 - Task 2 - Routes Report Question:** Open the **Diagnostics** console at the bottom of the FW1 modal and run `show ip route`. Paste the command and every line of output into the LMS quiz. Then answer: what is the firewall's default route (destination network and next hop), and which interface does it use?

6. **Configure DHCP.** Open **Services → DHCPv4 server**. The IT-Admins pool is already there; keep its addresses. Click **+ Add DHCP pool** twice, once for ``eth2`` (IT-Servers) and once for ``eth3`` (Guest-WiFi), and fill in each pool's subnet, default gateway, DNS servers (``132.235.132.73`` and ``132.235.132.79``), pool start, and pool end from your IP grid. Click **Apply**.

7. **Configure NAT.** Open the **NAT** tab. The ``10.0.0.0/24`` network is already listed. Click **+ Add internal network** twice and add the IT-Servers and Guest-WiFi networks in CIDR form. Click **Apply**. Only networks in this list are translated.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 3 - Task 2 - NAT Report Question:** From the **NAT** tab, record the outbound interface and every internal network listed, and paste that into the LMS quiz along with the output of `show ip nat translations` from the Diagnostics console. Then answer: which networks, in CIDR notation, are currently being masqueraded?

8. **Give Server1 its static address.** Double-click Server1 and configure it from the reserved low end of IT-Servers.

    ```
    ip <Server1 address>/<IT-Servers mask> <IT-Servers gateway>
    ip dns 132.235.132.73
    ```

    **Note:** the Linux commands work too, in two steps: ``ip addr add <Server1 address>/<IT-Servers mask> dev e0`` sets the address, then ``ip route add default via <IT-Servers gateway>`` sets the default gateway. Either way, ``ip route`` shows the gateway on the ``0.0.0.0`` line flagged ``UG``.

9. **Test from IT-Admins.** Double-click PC1, get a lease, and confirm both commands succeed.

    ```
    dhclient
    ping 8.8.8.8 -c 4
    dig google.com
    ```

10. On **PC2** (Guest-WiFi) run `dhclient` and confirm it **gets a DHCP IP in the correct range**. DHCP works because the request never leaves the segment.

    **Do NOT expect internet from Server1 or PC2 yet.** Their interfaces have **no rule**, so routed traffic hits the default deny. `ping 8.8.8.8` fails from IT-Servers and Guest-WiFi at this point. That is expected, because a brand-new interface is closed. These interfaces are opened in Task 3 and then locked to the real policy in Task 4. PC1 on IT-Admins already has internet via the IT-Admins Allow All that came with the starter.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 4 - Task 2 - DHCP Report Question:** From **Services → DHCPv4 server**, copy every row of the leases table (Iface, MAC, IP, Hostname) into the LMS quiz along with the pool settings for the IT-Servers and Guest-WiFi scopes. Then answer: what are the pool start, stop, and gateway for each of the two scopes you added, and which clients currently hold a lease?

# Task 3 - No Rules!!!

Establish a baseline of connectivity **before** implementing restrictive rules, so the default behavior of an unfiltered network is visible. A new interface has no rule, so it cannot pass anything, not even to the internet. To create an "everything works" baseline the two internal interfaces need Allow All rules. Task 4 replaces these wide-open rules with the real security policy.

11. Open **FW1 → Firewall**. Make sure the mode selector reads **Rule-based**. Expand the **eth2 (IT-Servers)** group and click **+ Add rule**:

    ```
    Action:      allow
    Direction:   in
    Protocol:    any
    Source:      any
    Destination: any
    Description: Allow All
    ```

    Click **Apply**.

12. Repeat the same **Allow All** rule on the **eth3 (Guest-WiFi)** group. Leave the IT-Admins rule and the WAN defaults as they are.

## Testing the baseline (all should work)

13. **ICMP / Ping:**
    - From PC2 (Guest-WiFi), ping Server1 (IT-Servers)
    - From Server1 (IT-Servers), ping PC2 (Guest-WiFi)
    - From PC1 (IT-Admins), ping Server1 **and** PC2
    - From PC2 (Guest-WiFi), ping `8.8.8.8`

14. **SSH:** from PC2, `ssh <Server1 address>`, and from Server1, `ssh <PC2 address>`. A password prompt means the connection got through.

15. **HTTP:** from PC2, `curl http://<Server1 address>`, and from both Server1 and PC2, `curl http://google.com`.

16. **Capture the baseline.** Right-click the wire between **FW1 eth2** and **Server1** and choose **Sniff**. With the capture running, re-run the HTTP test from PC2 and the SSH test from Server1. Set the filter to ``tcp.port == 80``, use **Copy** to keep those rows, then change the filter to ``tcp.port == 22`` and copy those rows too. Close the capture.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 5 - Task 3 - Baseline Capture Report Question:** Into the LMS quiz paste both sets of capture rows from step 16. For each, give the source address, destination address, and port of the traffic. Then answer: with Allow All on both interfaces, every one of the tests in steps 13 to 15 succeeded. Which of those flows would you expect a real security policy to forbid, and why is "it works" the wrong measure of a firewall?

### Pre-Lab Deliverable

- IP Grid
- Draw.io Network Diagram (with appropriate labels)
- Firewall configuration: interface assignments and IPs, DHCP settings for both configurable internal networks, and the NAT list
- Make it to the **end of this section** BEFORE lab on Thursday

```diff
@@ Students should at least be to this point by their Thursday lab session @@
```

![](./images/Pre-Lab-Deliverable.png)

# Task 4 - Rules, Rules, Rules!

## Security Policy

Current state: all three internal networks reach the internet.

New state:
- **IT-Admins is the trusted management network.** It has full access to IT-Servers, Guest-WiFi, and the internet. **No other network may initiate connections to IT-Admins.**
- **Guest-WiFi has internet-only access.** Guest-WiFi to the internet is allowed; **Guest-WiFi to IT-Servers** and **Guest-WiFi to IT-Admins** are blocked.
- **IT-Servers has broader access.** Internet is allowed; it may **only SSH** (port 22) to Guest-WiFi initially (HTTP is added in Task 5); **IT-Servers to IT-Admins** is blocked.
- Traffic within the same network is not filtered by the firewall (it never reaches it).

17. **Disable the Allow All rules** on IT-Servers and Guest-WiFi. Untick the **enabled** box on each rather than deleting it, then **Apply**. Leave the IT-Admins rule alone.

18. Configure the **Guest-WiFi (eth3)** rules **in this order**. Use **+ Add rule**, then the drag handle at the left of each row to reorder. All source and destination networks use *FULL* CIDR notation.

    | Action | Protocol | Source | Destination | Port | Description |
    |:------:|:--------:|:------:|:-----------:|:----:|-------------|
    | deny   | any | Guest-WiFi net | IT-Servers net | | Block Guest-WiFi to IT-Servers |
    | deny   | any | Guest-WiFi net | IT-Admins net  | | Block Guest-WiFi to IT-Admins |
    | allow  | any | Guest-WiFi net | any            | | Allow Guest-WiFi to the internet |

    Click **Apply**.

19. Configure the **IT-Servers (eth2)** rules **in this order**. Order matters: the specific SSH allow must come **before** the block rules.

    | Action | Protocol | Source | Destination | Port | Description |
    |:------:|:--------:|:------:|:-----------:|:----:|-------------|
    | allow  | tcp | IT-Servers net | Guest-WiFi net | 22 | Allow IT-Servers to SSH to Guest-WiFi |
    | deny   | any | IT-Servers net | Guest-WiFi net |    | Block IT-Servers to Guest-WiFi |
    | deny   | any | IT-Servers net | IT-Admins net  |    | Block IT-Servers to IT-Admins |
    | allow  | any | IT-Servers net | any            |    | Allow IT-Servers to the internet |

    Click **Apply**.

20. **Inspect the rules.** The **Hits** column beside each row counts the flows that matched it. For a live read, run `show acl` in the Diagnostics console, which lists every rule with its current hit count alongside the enable state and default policy.

21. **Test ICMP.** Watch the canvas: a blocked flow pulses the firewall red.
    - **FAIL:** From Server1 (IT-Servers), ping PC2 (Guest-WiFi). Only TCP 22 passes that way.
    - **ALLOW:** From PC2 (Guest-WiFi), ping `8.8.8.8`.
    - **FAIL:** From PC2, ping Server1.
    - **FAIL:** From PC2, ping PC1 (IT-Admins).
    - **ALLOW:** From PC1 (IT-Admins), ping Server1 **and** PC2.

22. **Test SSH from IT-Servers.**
    - **ALLOW:** From Server1, `ssh <PC2 address>`.
    - **FAIL:** From Server1, `curl http://<PC2 address>`. Only 22 is allowed to Guest-WiFi; 80 is not, yet.
    - **FAIL:** From Server1, `ssh <PC1 address>`.

23. **Test internet access.** From PC1, Server1, and PC2 in turn, run `curl http://google.com`. All three should succeed.

24. **Test Guest-WiFi restrictions.** From PC2, `ssh <Server1 address>` and `ssh <PC1 address>`. Both should fail.

# Task 5 - Rule to Allow WWW Traffic (Port 80)

25. **Add an HTTP allow rule to IT-Servers.** On **FW1 → Firewall → eth2**, click **+ Add rule** and place it **above the deny rules**:

    ```
    Action:      allow
    Direction:   in
    Protocol:    tcp
    Source:      IT-Servers net
    Destination: Guest-WiFi net
    Port:        80
    Description: Allow IT-Servers to Guest-WiFi HTTP
    ```

    Click **Apply**. **Important:** confirm the order on IT-Servers is **Allow SSH 22**, **Allow HTTP 80**, **Block to Guest-WiFi**, **Block to IT-Admins**, **Allow to any**. If the HTTP allow sits below the block rules, HTTP still fails.

26. **Test HTTP access.** From Server1: `curl http://<PC2 address>`. The page should come back.

27. **Verify SSH still works.** From Server1: `ssh <PC2 address>`.

28. **Capture it.** Right-click the wire between **FW1 eth2** and **Server1**, choose **Sniff**, filter ``tcp.port == 80``, and re-run the `curl` from step 26. Copy the rows showing the TCP handshake and the request. Close the capture.

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 6 - Task 5 - HTTP Rule Capture Report Question:** Into the LMS quiz paste the capture rows from step 28. Give the source port, destination port, and what each row's Info column reports for the packets that open the connection. Then answer: how does this capture confirm the new IT-Servers to Guest-WiFi HTTP rule from step 25 is passing traffic that the default deny previously blocked? Compare this against what happened on the canvas in step 22 when the same `curl` was blocked.

> **Lab Question 7 - Task 5 - Firewall Report Question:** Run `show acl` in the FW1 Diagnostics console and paste the command and every line of output into the LMS quiz. Then answer: in order, what rules are configured on the IT-Servers interface (action, protocol, destination, port), what does the default policy do, and what are the current hit counts on the SSH and HTTP allow rules?

# Task 6 - Documentation and Deliverables

29. Create a table/chart (Excel or Google Sheets) similar to the Task 1 grid, expanded to show the addresses used by **each device** during the lab.

30. Using Draw.IO, develop a network diagram of this project. It must:
    - Use shapes from the ITS scratchpad
    - Be turned in as a **PNG** file
    - Place **interface names** in the appropriate places
    - Place **IPv4 IPs** on the diagram for all objects with the appropriate interface name
    - Add **colored LAN squares** to denote networks, with network numbers and mask in the colored boxes
    - Inside each colored network box, denote the **DHCP range(s)** used
    - Show all **three internal networks** (IT-Admins, IT-Servers, Guest-WiFi) connected to FW1 and the WAN

## Lab Report Question(s)
The answers to these questions go into a quiz that's in the Learning Management System (LMS) for this course.

> **Lab Question 8 - Task 6 - Final State Report Question:** Turn in three items: the completed IP grid from step 29, the diagram PNG from step 30, and the submission URL from **☰ → Generate URL/State → URL** pasted into the LMS quiz as text. Then summarize the final access matrix between your three internal networks (IT-Admins, IT-Servers, Guest-WiFi) in each direction, saying for each whether it is allowed, restricted to specific ports, or blocked, and confirm all three networks still reach the internet through NAT.
