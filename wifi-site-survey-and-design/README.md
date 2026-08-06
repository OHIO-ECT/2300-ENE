# Wireless Networks: Site Survey, Coverage and Multi-SSID Design

## Goals
- Read a floor plan as an **RF** problem: what a wall is made of matters more than how far away it is
- Run a **site survey** - move a client through a building and record signal strength at fixed points
- Explain the difference between **"weak"** and **"nothing"**, and why a client that still shows an IP address may still be off the network
- Place a **second access point** to fix a coverage hole, using a wired drop that already exists
- Build a **channel plan** and measure what co-channel interference actually costs you
- Design and build **multiple SSIDs mapped to multiple VLANs** so shop employees and shop equipment land on separate networks
- Apply the addressing, DHCP, trunking and inter-VLAN routing you already know to a wireless deployment
- Provide answers for all **Lab Report Questions** in the LMS

## Resources
- **ENE, the Educational Network Emulator: <https://www.its.ohio.edu/ene>** - both parts run here. Nothing is installed.
- ENE documentation: [Student Guide](https://www.its.ohio.edu/ene/docs/student.html) and [Faculty / Power-User Guide](https://www.its.ohio.edu/ene/docs/index.html)
- Addressing, DHCP, NAT, VLAN and trunking practice from previous labs
- This week's readings on wireless networking
- Lab notebook

## Working in ENE

Both parts are completed in the browser at <https://www.its.ohio.edu/ene>. Each part is its own ENE project, pre-built up to the point where the actual lesson starts, so you are not spending your lab session drawing floor plans.

**Jump straight to a part:**

- [**Part 1**](#part-1) - Home WiFi: survey a house and fix a dead zone
  - Part 1 has **no pre-lab**. Its addressing is given to you.
- [**Part 2**](#part-2) - Enterprise WiFi: cover a shop floor with multiple APs and multiple SSIDs
  - [**Part 2 Pre-Lab**](#part-2-pre-lab) - design the new shop networks before you build them

### The controls you will use

| To do this | Do this |
|---|---|
| Move a device (this is how you survey) | **Drag** it. Everything is on a physical-scale grid - moving a client really does change its distance to the AP. |
| Open a client's terminal | **Double-click** it. Type `help` for the command list. |
| Configure an access point | **Double-click** it. Tabs: **Ports**, **SSIDs**, **Tables**. Radio settings live at the top of the **SSIDs** tab. Changes are a draft until you press **Apply**. |
| Configure a switch | **Double-click** it. The **Ports** tab is a table: Port / Mode / VLAN / Allowed / Native / Description. |
| Configure a router | **Double-click** it. Tabs: Interfaces, Services, NAT, Routing, Tunnels, Tables. **Diagnostics** at the bottom gives you a `R1>` prompt. |
| Add a device | **Drag** it out of the **Templates** palette on the left. The **WiFi AP** tile only appears in Advanced Mode - both starter projects already have Advanced Mode on. |
| Wire two devices together | **Click a port** on one device and **drag to a port** on the other. |
| Connect a client to WiFi by hand | Drag a wire from the client's `e0` to any numbered (wireless) port on an AP. A **Connect to WiFi** dialog asks for the SSID and password. If the client already remembers that network, it just joins. |
| See the coverage map | Toolbar **Heatmap** badge. The **Both bands** badge next to it cycles Both / 2.4 GHz / 5 GHz. |
| Inspect a wall | **Double-click** it (or right-click -> **Properties**) for **Wall Properties**: material, attenuation in dB, and a label. |
| Capture frames on a wireless client | **Right-click the small port circle** on the client (its `e0` NIC) and pick **Sniff e0**. Beacons, the 802.11 association exchange and the WPA2 four-way handshake all show up. Stop it with **Stop sniffing e0**. |
| Capture frames on a cable | **Right-click the link** and pick **Sniff**. Use this on wired runs only - see the warning below. |
| Copy capture rows as text | Click a row, **Ctrl+click** to add or remove, **Shift+click** for a range, **Ctrl+A** for everything the filter shows, then **Ctrl+C**. You get tab-separated text with a header line. |
| Save your work for submission | **&#9776; -> Share -> Generate URL/State**, then **URL** and **Copy**. |
| Screenshot the topology | **&#9776; -> Share -> Save PNG**. |

### How ENE models radio - read this before you start

Both projects run with **Physical Scale** turned on, so canvas distance is real distance: **one fine grid square = 2 feet**. The `wifi` command reports distance in feet, and the signal curve is calibrated to a real indoor environment.

**Signal strength is reported in dBm - a negative number, and closer to zero is better.** ENE turns it into the same bar count your phone shows:

| Bars | RSSI | What it means |
|:---:|---|---|
| 4 | -50 dBm or better | right on top of the AP |
| 3 | -50 to -60 dBm | good |
| 2 | -60 to -70 dBm | usable - this is the edge of the cell |
| 1 | -70 to -80 dBm | **the client hears the AP but will not stay associated** |
| 0 | worse than -80 dBm | nothing - the AP is not detectable from here |

**Below 2 bars, ENE drops the association.** That produces the single most important behavior in this lab:

- At **2 bars or better**, `wifi` in the client's terminal prints a live association with an RSSI, a band, a channel and a distance.
- At **1 bar**, the wireless link disappears from the canvas and `wifi` prints `no wireless extensions.` The client is *not* on the network - but `wifi scan` still lists the AP and still gives you a number. **Use `wifi scan` to record signal at a point where the client will not associate.**
- At **0 bars**, even `wifi scan` reports `no access points in range`. That is a genuine dead spot, and it is a legitimate survey result.

A client that has dropped off WiFi still shows its old DHCP lease in `ip a`. **Do not judge coverage by whether the client has an IP address.** Judge it by `wifi` / `wifi scan`.

**This is also why you never sniff a wireless link.** When a client falls below 2 bars, ENE does not grey the wire out - it *deletes* it, and builds a brand-new one when the client comes back in range. A capture attached to that link dies with it, and the capture window closes. A capture attached to the client's **NIC** is bound to the card, not to any wire, so it survives the drop and is still running to record the rejoin. Sniff the link for wired runs; sniff the `e0` port for anything wireless.

**What eats signal:**

| Cause | How ENE models it |
|---|---|
| Distance | Log-distance path loss. Every doubling of distance costs about 10 dB. |
| Walls | Each **RF Wall** segment crossing the straight line from AP to client subtracts its dB rating: glass 2, drywall 3, wood door 4, brick 8, concrete / cinder block 12. Doorways are gaps in the wall - a client standing in a doorway is not paying for that wall. |
| Metal objects | An **RF Obstruction** (furnace, machine tool, appliance) casts a shadow *away from each AP*. Move the AP and the shadow moves. |
| Noise sources | An **RF Jammer** raises the noise floor in a radius around itself regardless of which AP you use. **More transmit power does not fix a jammer.** |
| Neighboring APs | Two APs on the same 2.4 GHz channel interfere. On 2.4 GHz, channels within 5 of each other overlap, which is why **1 / 6 / 11** is the classic non-overlapping set. Every listed 5 GHz channel is non-overlapping, so any two different ones are clean. |

**2.4 GHz vs 5 GHz:** 5 GHz starts out stronger close to the AP and carries a much higher data rate, but it fades faster with distance and loses roughly **1.6x more** to every wall it crosses. Past about 15-20 feet with a wall in the way, 2.4 GHz wins. Clients in ENE steer themselves between the two bands, and `wifi` tells you which band you are actually on.

**Transmit power** runs 1-5: Low / Reduced / Normal / High / Max. Each step is about 8 dB.

<a id="part-1"></a>

# Part 1 - Home WiFi: One AP Is Not Enough

### ENE Start Point Open a project named **WiFi 1 - Home Coverage**.<br>If you are asked, choose *Open in a new project*.<br>
**[WiFi - Part 1 project in ENE](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACAdQEsAxFhgBSQCcAXBgEZsIAO4BnAHKoMkEKw7CGFBgAkA9ugYBhDWDS8kAcwzx+EzNFrQAbBVoAOBwFYSNSC9uehAOi+0AFqi-BoADho4GsYAnlCgEDDwAMZICGBIlpCgYWnxIAAeUI628HGQFACcACwAvvAAXhpaULS+traVLvUgyRoArgj8hlmgyTgsaENQ1fAShga8UELwvAPDS0kgAGYsvGhiSDg4y3NiLPzJABZQcL1R-QAmt40aCHLWcwgopyBIYS8QLxthpbj1HmgwCxkmgsgBtUAsZ7yCFgAD6tmq+FoIRiYTkQJBoiKkCEtmoZSgAHYhBSQFcNBJ+Mh0Jg2P1eMgYaI+ghdsZ4j0xLcXPAbjBRSA8Pg0DguIzMKEAfVEciQKi0Y5qJVtrj8ZhgaD4CTOisQOVoC4qWLGczZGy9mgwnhuSk3vzBfBhZAqZLxZaVSAkZgNUhoI4zCB+HiCYbiTMrZTPLYzQymSyCQBBMLOlhpGGWN18lgC7JCqAuWhi5a+3AEWXyrJAktXfiiaWygDy2228zb2UKUBqviEVJo1Bc1FplRqXSTlWovgn1RnQhcLmqXmojmtfwQ1w0mxATL4bdqgeDKMhaOSo+e5hjmHGA3vg9JtKTQkcjht6ft8jIfFkn4Xh+h+IsPQHFgJDCIg1RgtBgNA8CQBQJBkkwFxoE8apIHod8YGw2gRHgCEmRYZB+BYN54VADNME7K5qIYABVBAWEWCQLhiBgABEpDIEigwBeRaWgXwaBcXxKl8X1RHmXgoQLKA4XVBBLAAXUDej5EY5i2I4kZuL4gToFEFgRJAMSJInCT6F8aohIUpTYRUtTNO0-8QGMZpjBwNBfD6FCLMwRxfDCiL5IWaFXMgVTW34AFSPU+SJBuLTYDorzHnU3wfOifzzMsiKHIcqLFJi+F6X4RLRBywtjzSkAMqy1l5GfJ5tjwfZApaeAQtEkchqc6LlLi6rauShqJCalrEC8tAClQZ0AqCorMAXEdHGqCSySXapypcqqEqS9zUvS2oMqles5QVdqpg2EALzVDU0FoWwMIffV5DWfpHuNZZbCrc0oGoIHfztNqQE0dAAHEmB5d0S3yCiNm2dDYtANB+CuHEBzI5JeAsqi3kwJhMykBgAApAMQkCwIYVJ8H8gBKeT+CQKiMKgyzoB2rp-HE6gqVENCJAAaysdcJOly0pJxHokEeFAKJYkT6bQeA0O5kAsJwvDaAI6AiLMnpsauER8dhQnieohBMBhtAGAAGQp9nOehFHLKESpxLJMK-EtA6tcySX5DlmWpIjhX4CVlWEDVqANZDnW9Y3A2jaI6gnp6E8uYAJXWWKESDNUGXQYwxAoCFdVI2EqMou3MDaFvfFoAB6HF4HeAp+E0Xn+akrCRyejTu85-IpgIfzkWToF+n82jS8wcu0ErihKK7+f-KkMCZU2IRgfWfABgQR4iCGQx0e5eRza3iQBl4GEpGxsRDzDqzfZHWwA7b9u+ZCEYdSeASb23kGLAAjv0QwSsMCXXBFcZIYQyALEMJPZAzM0Cz1AprEAERIhLxYNfAk5shJT0wdg6Bcx+j4HeP2T+fsf5DQ7gAuu6MF78FhpzA4SBygMO-r-IOdV1IoMUmg8OtAZJfgclSdoQl6qiMWGZCRUiwrVFkbYMyuA0CZDQLxDkHs3goO5iUao9BSJaCQBRGQUNV6+D4LkUQ+CcBkA5gITAPtGG-0PlvZxABRM+Hiv7+2GjOUe55Y6PAyPuLBSccF1hlLdJsMJL5LH6ryMgqRCp4QcgkrsPY+z5BJNI4WlRfQzm3D-aopQQYwB2uGCctgqTfkqOSY2WFY77gZEeFWjxHiFQiaqEM15D4uEIF9AkEhziXBuADUkLhKhJk3Is+ktodIgDIEwISvJII5EPPwPQxZSygEtqAAmRMwigIdloNA8MGCkKevAZRZzrYXKufIeGFBMxcHuTjGOIBs5WwkDbS5TcURrDCHxIQKgGATChAgYwDA1gtB6AdIFIL3nqghXxaAMKrhHBwIzKIhSeguHyOc22pNwXhD4tQGFxg+AmCdjKLpjyQC2HJa8ylYCQBcB0BQbsuxuQRPpEiNAbF+jzEePKAQzsbpZA1j0DsSSnwPTQfACIAhGwXDtqMKyRTAZJmBlxCEipwhsueW+agdwLR0hNbGFsZ54CAtACSSU5RrVzDFZgE+NUUXwDRa64oSZPXHm9fIX1oQfg9A5QOEkobyjGvDVGc1PQRZxuDbU0N9qfUaD9dG+AjgDU+hDXcHNEa81RpzukoxWS5BtDqJlZeV50TQG2NUJAepJnTOuPGSAE53UzDoBDdZnzvmIyOfkcWFE1T-CcfsrInxGpIiXusgAQhofAqR+AUEdk4iWmBYYaA3VuzmEhrB2FEGAPAYChCXXgPgGal4QA2EgNUHQkBeKZjwkISAfjv20GDlGAo8oxDiNmCAGU6EaIBOnrEyAc98BpEeGSgc5CZ5xKocB0D4GRVK2iTCShuDlWNlVak8yGS62tH8Bq-Z2rQF6rvsW4GHrJTlqlGgbYZ5BnNvVNeaoaBtRdqfBMB6fbfRmnKJWXcaZIYEjlZc81EFkYDm1phbC6d8LVMgDoagkBMSiw0KalEiDTriwQBoMQCAX78DfrwcWS8n1qhPdu3dNz90fyPS5s9F6OX3t6JEQ8PqcDQLZdCWtRx600bwXRxkOqaKTzxkGiURqvXGZTcqHjz6NS2EeOGYT7VRPTDmVaFZHq5yrL-FDMgaEBAUBIAANQnbs1C6F1P63wi4Ngn6-E+hFlrIzBJHimdEOZyz1nX7v0cyazA3md17o1Qej5x7N3bvPTYPzY8AtRCPGEDkK0wuUci9R2wz1hnokcLefrUZHyFcmMVt8zSWOg0PiOryfKBU9his1lToA1PyDTrhfClRutCGwmuoSKBBshhG26HbmBjD7CmIdiL2S2iSk1fwejurEvFq-CGpN6XI0oqVTdUj8glSPKGS2tENJqjJBpHlgrhIjRvkcnScoNI6SyfWUwbhvA0RqB0f9ALk6yxehFNWFL11Enk4y3VaCzpeE2IJHzjY6hhdoP8xMBADmVLU6lBQQ49tY6cpcnBc7N47zzvcbff5hArbm5eteN6H0bf0KY1ltUOAKA3tEJ2x3MULc09d59GLtuQAPJ6A7l5TvLejPGeH+hIgveYB9-8ISAfY9B+d629tnbaMR89w+s3Of4+0DGe7qw1aDc+7CGHrPfG4808u6OKvdu2Ux6b2XmnCf2-srZX0eHFOdEnDO-IH35xdgUH4BAU3geYTB6bxiPLRbC8e-t6Xxfue0Rto7f302scZoaG5qAJzs3Vuczc6yRbnmVunosL5q9hgiGTCI6nifuuMSODsNABnQHG9UQe9l8BMhN19MA3pO8t80Al8NQ98C8k8PE2VMgH5T9l1nNL95t3Nb9D1781sn94BFhX94NFV-Mmh3hCE1QGhd80BOM+01xnt+1KwJd+1zF6RQY2DlVD1GVTBEZh9vIjA4g8kVUKdwgKAiZjBWx2wbpBVClIAEAF4cBcAT9xYSCcFx8QBqDqg+lIxilmDalbB9DvQGCpcfFhDMAWIqIJhowGB24GAABZRCfFdiLJPgoLeQRHXhaQ2XO6DLX3TjNsYQ2Q7GKABQ44ZQ5IVQ9-JtZ9agj6ZIV8eNNg8oQw4GYw-Q8UMwmXWUTAOVQYR4XgHiOw+wp4Nwo8TwoQ7IkQvw-yLjbw-JXsEI+QxQiIqIzDNADQ6gxwfALdPtTcRgy0NI5YS0KXdpcw+QNgDQGIdVbbdwgQ2gk3KouXJUfwuooIgpJosIpQqUFQtQ6BTotEJAI4xPN1WsWpQYlg6wYGf0EYqo3IjiCiRFQuPqWYo8ZmULYQ5YsQ2owIqo4I-sLY1ovYjomIqgm8GcBAkkKkM4i0Iw4Yv0W4W4rg+QNdLBZFFABgbOOHOYvbXgA7T43wlYn4+onAf40IlonYyI4Eg4tAFpPtSoZIkUIYmANg8UOgYGZEkAewzIdXVEgo5oFCIfHEiiSWAkpsIkgIkksk5o8IyktohDdQ0EzAagr8ZpPo-Q8odRSUb0foqXM4zktQAlMohHJHRYkjQk74yU9YxogEikqIKk6Ig3ag4WJpdUxg9cZki49glkjkm6TAAAaQuGuCmFsL4gokeONPkEPDSF4LFLNTCHEMdSlI2NtNlPtPlMVSVPkGoK8C8HE0ZM8DhNJFuP9E4L9JRLRIFIYC0VeMwFxPxKWItITOJOtLkMBLlOpKzM0Npw3DJTmR-0HULOZLOMyLB3GJADXU5lmVrJHyOBJK+ObKtL+JTPJLTN2MdN42oJqGoCAxJAHKTA6DuG9BHOKB-DuPkGdgomR2xKPGGDnLjNEMXLWOXJtNXO2PTM7KdLRHwGtSxLfAZPdKLKEDHO9KuPHO5KZEMAYEnJxkjKjFH3nKbNWN+OVWlPbI-I3NiLRDyzB3oOIhtQrCLO-FGLLMSTJl8CIF8B0F8DgrCBFMQvFMtOfNQpXJlPfPXPaP82GF7koMVEOOxA5TmT5kk0RJqW4voSIDIB+QhFq2SBhRxidj6CQAKHuVSQkAYCuEMACgAB0EBHY7kABqBgMdH5PgJ2cbLBBgfAHiBShgSSrgXwXS3iTsBgKQTsEgBwzsBrPxBgEgNQPxewmi+AEEIYMgFgBoOQECo4EsHlFs8QW4a1DQ-gcE7YPst8MkAiyARwNg8SzATJSLSABgN4J2XYd4BgRHJEBgCQKBMyhgAAXmrIYGfJCv4DCoiuWDpGiuMFislKSrRFpLQF3KgEMMHOoB3PMEWnoThC4CEA0lEBarasis6omG6rT16q7OSq-EeD-LdQ1OGr5gmt7kwGmugDmuCreFavCqWtjhWp6ufJ1NoD6uFmSBrJJBXAgw9WHXgqOvkGmuoDOp2AusWo6pupirWrqL6q8HwCEhJD5g+uGvekOqmq4GqABoWqupBr+FuvBqdQN2St9CQC3j3PDBDTHCRuOq4BcDRqBoxtJGWrBon3WrxrRBqEcFrke0nAPJ-nJt+q4FsGptCtpo-CxoZo4who2u-OFl0OWFoGFiWUch5pAGmqpAFsuvarptBtWsZvFuZry1y3pIWQPN9kVumscFVuBo1pFq1rFtxt42Su2DXDDzdR-wJ0lFyt+t4lmvmppvVqiuxu1t+Ier6ugCECxD7R3A52pGNhNt4lOu9sFt9ruC6ruttufWSrMWoEhNuHBizSpGBndqVt4n+vjrVsiqTv9pttHi9AJV4vkEOGODRAduIn92LV1POMrGj1buIvbseofXTN4gdzPLQg2DzBOAjSJkiKp143rpwF31oG2C3kbzeu7thN7sg2LSwkHMGOj37odwg2HpfznLruaGeA0JnrRGoG2EeHZqXorFuNXs7ozU8BXqZJ3pUIHszQPqJiPsgwnsljPoJTRBcEQkjFvufrPIfpLyfqaS3o7r7vfodzuC-tHoRzwBminufXPqpEeHwFfDAZgaTG3qgeS2yoGLgcg13s-v5xQfHuhH-q7PPsqFSAb2LVIcIfIa7z3JhNfvgciI-q2GQZ-r8hQIwbVHPp6MqETzAZ3FgbXs4aHG3HYbkcoaypDhHp-vwD-tEcwHPseCQEcAQLAYXAgZ4fXqfp8TIeUYQcBEEbHu8jQcsAAYbu2DKUqBbvMfoEscfuS0PnvtMeZmsdUda3Ubsc0boe0brsAegFaTXz+DxxsFke8fStoG4YlCsb4cQbUcPrseEfQacdnuqEcCtHcZ8ZScSeIfSqyMgYocCaHuoY0a0fyYxCpGqRKcqYLKIbMZ8aqdBgDF4fFn4bqZCZ9UaYYcAZKAnDaeKR6f7T6a6facYOqDmYCYyZsfqZyYcYifEEAaQCwgALxxmaWe6AqemYLN9HSYGcHqye-tCdGYN3PuSHZymYTEYPOaSbdT8Z9A4ZUaGeyZGfCaacExsGec8E+beZOf2sHPBZqdWYEfWdQZEaabBwdpBc0ShY4eLTHHRYucGeuZod-oBbGYbqnEgPn2SyxaTGhfkayrOe+cCaQfhY8M2aacrGSBvtYdpbkeLV9mxbfthd+Zuf+cnqadsG2BlBBZ5cpYxafrKV5f6f4YZeGaZcRaJdnojCVgldSapYOc5b5cuaoaVYJeFdVcOMeCYZBbbuqepctdBjpf5bxYacJfucAeSGSG6Itb2qYK5afptf0ztf1aCdsaFfoedYbrQHwCpEMdbs9dSPeZeYPN9D1dxeCb+doeNdDdnqEHwE6A9cYJgbjbfU9ZpGgCTb3odbsbfiMy2fPszpcFibAd9eLYLcbf9eTaDbTZDensAYWXURBZMKzWlZ8Zfq9dLeGPLafDeEJmxjgRNeaTBj7eHYnG9eS0ckyqXdHcDcZaNc7cwcAbKUtAtZAtY2XbZ09fXflYdxAvbdFyneGGrcAezdDr7bPcHfSqLdbcvcVdTZvf2DvaaZQ1lufdedfeKS1Y-bHZTcFfaknd-ZnYzcbsvprLAdHDlfmdhqPepHA7fXHePqraaZoDQEz2LRDsyu1afvZKlZxc-Zw5-enfvYbqWceEXuLQo9qTI+SyXco43a-ag-sZVfg5THwHZfI-fZPbetE43ava3d5Fvbg67YbuyqQFAbxxjZA9tbzaw4FfxbCfTfk9np1EqDwZY9U7E9BmHdjYvZmBo8rdPpNZlEuxBe3BMb9dM8LY06o4Ne-Z053bEcAb6SpCkZY4LIs7Q44OA7XuvYKJiBnvo9nu2GSFsCjafqtHKdC88FSetWOcg-xai5i-w+SAWRBZS9Jqy+peK9qS1J6Ei8KLy5NaxEKZBehNS+paa6WUTZo9y6NJFaQGFglY6bU8gAAqWW-Cq63c6+OFi81F9kEriZlYLMKccALaG9qU3o3f3q3Zs8m-0bXD6-dOWe5YLI9NG8NfG7HxNYZ0A1zba9K9btScq465q665NbQBcG2D-LAc3uu4LdSK+4e+i6e-g7XDQCQ8xfm-a7S8cAw7fXB+q-+4m6aZ3MeCI6fsh8yvu4h89fR5WYDfW8Nc25ZeoGSGY5R8x-B+peW81Jh7G8e-h9negCQGE5Xc9aO4hdBcHJZ+y5-tO8m8qB9mU+gcO4G6pEUZW-Idh9q-g+xEcCM6fuF+c455a9SYV5Udx+-fx-O+2CpBYdl6V4G61Hl7F+p7h7O-g9oNsEC5R5F6kz19148+w854rZPsm6EBe6S5Idt6W8F4i6N4l704vseBXEa694LbzvC+O+-e55ZeSG3BBf3NF9c7j850N5O5p5N794C+gGu2kc+cPM97zc0XD948j5NcqCQDJF26TAV4O7D7+9993YbvwAZLSqMeD9Z8lfj8L5y9T8m8eCpHbQlc+ar5lc0Ur6w9V94-V-g+2FsEEwlZH479Z8Pit8Iu95T+N8m7sCZzJeSY98X5mY5-F4B7983FvD7fwtH9c8Pih+hcP-h623w3zGBI1SuBiC4iyXyuyVIKAA)**<br>
*Tip: **Ctrl+click** (**Cmd+click** on a Mac) or middle-click the link so it opens in a new tab and these instructions stay put.*

## Part 1 Situation

A 1,900 square foot single-story home. The cable comes in at the **garage**, which is where the installer bolted the ISP's gateway to the wall. That box is a modem, a router and an access point in one, and it is not going anywhere: the coax terminates there, and the homeowner is not paying to have the service entrance moved.

In ENE that one box is drawn as two devices sitting next to each other - **HomeGW** (the router half, doing DHCP and NAT) and **GW-AP** (the radio half) - because ENE keeps routing and switching in separate icons. Treat them as one appliance.

The homeowner's complaint: *"the internet is fine in the kitchen and terrible in the back bedroom."* Your job is to find out how bad it actually is, in numbers, and then fix it with hardware that already exists.

![Part 1 floor plan](./images/wifi-part1-floorplan.png)

| Device | Already configured | Left for you |
|---|---|---|
| **Spectrum** (cloud) | residential ISP, `24.95.52.0/24`, gateway `24.95.52.1` | nothing |
| **HomeGW** (router) | `eth0` = `24.95.52.37/24` with a default route; `eth1` = `192.168.1.254/24`; NAT; DHCP server | nothing |
| **SW1** (switch) | 8 ports; ports 3, 4 and 5 are the three spare wall drops **D1**, **D2** and **D3** | nothing - but you will plug something into one of them |
| **GW-AP** (access point) | SSID `Bobcat-Home`, 2.4 GHz **channel 6**, 5 GHz **channel 36**, both radios at **High** power | **do not move it, do not re-power it** |
| **Laptop**, **Smart-TV** | DHCP, already know `Bobcat-Home` | the Laptop is your survey meter - you will move it constantly |
| **PC-Office** | DHCP, wired to SW1 port 6 | nothing - it is wired precisely *because* the WiFi there is bad |

**The one rule for Part 1: GW-AP does not move, and its transmit power does not change.** ENE will happily let you drag it, and dragging it would "solve" the problem the way replacing the customer's house would solve it. The service entrance is where the service entrance is, don't move it.

### The three spare wall drops

The house was wired for Ethernet when it was built. Three jacks are live and land on SW1, and the map marks each one:

| Drop | Location | SW1 port |
|:---:|---|:---:|
| **D1** | Living room media wall | 3 |
| **D2** | Hall linen closet | 4 |
| **D3** | Garage workbench | 5 |

A second AP can be plugged into any one of them. It joins the same `192.168.1.0/24` network as a plain Layer 2 device - **no new subnet and no new DHCP scope.** That is the whole point of adding an AP rather than a second router.

### Part 1 IP Grid (given - there is no Part 1 pre-lab)

Part 1 is a radio-frequency problem, not an addressing problem, so the addressing is done for you. This grid follows the same course conventions you have used all semester: **the default gateway takes the last usable address**, other statics start at the low end, and the DHCP pool sits between them. The DNS servers here are Spectrum's residential resolvers rather than the campus pair, because this is a home cable connection.

| Name | Interface | Address / Mask |
|---|---|---|
| ISP network (Spectrum) | | `24.95.52.0/24` |
| Home LAN | | `192.168.1.0/24` |
| | | |
| **WAN** | | |
| HomeGW | `eth0` | `24.95.52.37/24` |
| Spectrum gateway | | `24.95.52.1` |
| | | |
| **Home LAN - `192.168.1.0/24`** | | |
| First usable address | | `192.168.1.1` |
| Static / reserved range | | `192.168.1.1` - `192.168.1.99` |
| DHCP pool start | | `192.168.1.100` |
| DHCP pool stop | | `192.168.1.199` |
| HomeGW (default gateway) | `eth1` | `192.168.1.254` |
| DNS servers handed out | | `209.18.47.61`, `209.18.47.62` |
| Lease time | | 86400 s (24 h) |
| | | |
| SW1, GW-AP, second AP | | Layer 2 only - **no IP address** |
| Laptop, Smart-TV, PC-Office | | DHCP, from the pool above |

### Wireless credentials for Part 1

| Thing | Value |
|---|---|
| SSID | `Bobcat-Home` |
| Password (WPA2 PSK) | `GoBobcats2026` |

## Task 1 - Get Oriented

1. Open the Part 1 project in ENE if you have not already (link is above). Confirm the toolbar shows the **Advanced**, **Heatmap** and **Scale** badges. The **Scale** badge being lit is what makes distances read in feet.

2. Study the floor plan on the canvas. Zoom in on a few walls and **double-click** them to open **Wall Properties**. Compare the garage's cinder-block exterior, the brick-veneer wall between the garage and the house, an interior drywall partition, and a window.

3. Double-click **GW-AP** and look at the **SSIDs** tab without changing anything. Note the SSID row, both radio enables, both transmit powers, and both channels. Close with **Close**, not Apply.

4. Double-click the **Laptop** to open its terminal and run:
    ```
    ip a
    wifi
    ```

## Task 2 - Establish the Baseline

Before you measure anything, prove the network works where it is supposed to.

5. With the Laptop still in the living room, run:
    ```
    wifi
    ip route
    ping -c 4 192.168.1.254
    ping -c 4 8.8.8.8
    ```

6. Note the `Signal level`, the bar graph, the `Band`, the `Channel` and the `Distance` in the `wifi` output. Every one of those is a live measurement of where the Laptop is sitting right now.

> **Lab Question 1 - Task 2 - Baseline:** Paste the `wifi` and `ip route` output from step 5. Then answer: the Laptop was never told an SSID, a channel or a band, so name the two things it *was* given that let it join `Bobcat-Home` on its own.

7. Scan everything the Laptop can hear from here:
    ```
    wifi scan
    ```

8. Drag the Laptop about ten feet and re-run `wifi`. Watch the RSSI and the distance change. Put it back.

## Task 3 - Walk the Site Survey

This is the ENE version of walking a building with a tablet. You are going to move one client to eight marked positions and write down what the radio reports at each one.

9. The canvas is marked **P1** through **P8**. For each point, in order:
    - **Drag the Laptop** so its icon covers the marker.
    - Wait about two seconds. The AP beacons once a second, and association and roaming decisions happen on that tick.
    - **Double-click the Laptop** and run **both**:
      ```
      wifi
      wifi scan
      ```
    - Record the results in the table below.

    **At the points where the Laptop will not stay associated, `wifi` prints `no wireless extensions.` That is data, not a failure.** Take the RSSI and bar count from the `wifi scan` line for `GW-AP` instead, and write "not associated" in the last column. If even `wifi scan` says `no access points in range`, record the point as 0 bars / no signal.

    **Expect one or two points to land right on the line.** -70 dBm is a hard edge: at -70 the client associates, at -71 it does not. A point sitting within a couple of dB of that edge can change its answer depending on where exactly you dropped the laptop - and there is no "correct" reading to find, because the point genuinely is on the boundary. When that happens, record the number you actually measured, tick *not associated* if the link dropped, and write **marginal** beside it. Marginal cells are a normal survey result, and they are the ones a designer fixes.

10. Complete this table. Signal and bars come from whichever command reported them.

| Point | Room | RSSI (dBm) | Bars | Band | Distance (ft) | Associated? |
|:---:|---|---|:---:|---|---|---|
| P1 | Living Room | | | | | |
| P2 | Kitchen / Dining | | | | | |
| P3 | Foyer | | | | | |
| P4 | Garage | | | | | |
| P5 | Bedroom 3 | | | | | |
| P6 | Bedroom 2 | | | | | |
| P7 | Master Bedroom | | | | | |
| P8 | Master Bath | | | | | |

11. Park the Laptop at **P7** and leave it there for a moment. Look at the canvas: the Laptop's icon carries a pulsing halo. That is ENE showing you a client that remembers a network and is scanning for it without success.

> **Lab Question 2 - Task 3 - The Survey:** Paste your completed survey table from step 10, plus the raw `wifi scan` output from **P7**. Then answer: list every point where the Laptop could **hear** the AP but could **not stay associated to it**, and give the RSSI threshold that separates those points from the ones that worked.

## Task 4 - Read the Coverage Map

Your eight points are samples. The heatmap is the whole picture.

12. Click the **Heatmap** badge in the toolbar. Coverage paints across the canvas: warm where signal is strong, cold where it is weak.

13. Click the **Both bands** badge to cycle to **2.4 GHz**, then to **5 GHz**, then back to **Both**. Compare the size of the two cells.

14. Look at where the coverage falls off and match it against the floor plan. Trace the straight line from GW-AP to the master bedroom and count the walls it crosses. Double-click each one to read its dB.

15. Take a **&#9776; -> Share -> Save PNG** screenshot with the heatmap on.

16. Turn the heatmap off again before you keep working - it is easier to drag devices without it.

> **Lab Question 3 - Task 4 - Walls, Not Distance:** Upload your heatmap screenshot. Then answer both:
>
> **a.** GW-AP is about 50 feet from survey point **P7**. Create a table that lists every wall a straight line between the GW-AP and P7 crosses, with each one's material type and dB blocking, at the bottom of the table provide a row that totals the dB.
>
> **b.** Comparing the 2.4 GHz and 5 GHz heatmaps: which band covers more of the house, and give the two separate reasons from the RF model above that explain it.

## Task 5 - Watch a Client Join

Coverage is only half of WiFi. The other half is what happens on the air when a client associates.

17. Put the Laptop back at **P1** (living room) and confirm `wifi` shows it associated.

18. **Right-click the small port circle on the Laptop** - its `e0` NIC, not the wire - and choose **Sniff e0**. A capture window opens titled `Sniff: Laptop.e0 (interface)`, with a dotted connector back to that port. Leave it running. A beacon frame arrives about once a second.

    Capture the **card**, not the wire. You are about to walk this client out of range, and the moment it drops below 2 bars ENE deletes the wireless link out from under you - a link capture would close with it, right before the part you came to see.

19. Now force a re-association. Drag the Laptop out to **P8** (master bath) and wait for the link to disappear from the canvas, then drag it back to **P1** and wait for it to rejoin. The capture window stays open the whole time. Watch it fill.

20. In the capture, find the join sequence: the **Probe Request / Probe Response**, the **Authentication** pair, the **Association Request / Response**, and then four **EAPOL Key** messages. Select those rows (**Ctrl+click** each, or **Ctrl+A** for everything) and **Ctrl+C** to copy them as text.

**Capture now - question 8g.** Paste those copied rows somewhere you can keep them. Once you move on, this exact join is gone.

> **Lab Question 4 - Task 5 - Association:** Paste the copied capture rows covering one complete join, with the header line. Then answer: the four EAPOL Key messages are the WPA2 four-way handshake. What does the AP and what does the client each already have to know *before* those four frames start, and what would the last frame look like if the Laptop had the wrong password?

## Task 6 - Pick a Drop and Install the Second AP

You now know which part of the house is unusable. Fix it.

21. Look at the three spare drops **D1**, **D2** and **D3** on the map. Before you install anything, predict which one will cover the dead area and write down why - in terms of distance and walls, not "it's closer."

22. Drag a **WiFi AP** out of the Templates palette on the left and drop it on your chosen drop marker. Rename it if you like (right-click -> Rename); this write-up calls it **AP2**.

23. Wire it in: click **AP2's `eth0` port** and drag to the SW1 port for the drop you picked - **D1** = port 3, **D2** = port 4, **D3** = port 5.

**Capture now - question 8c.** Double-click **SW1**, open the **Ports** tab, and screenshot it showing which port AP2 landed on.

24. Double-click **AP2** and open the **SSIDs** tab. A new AP ships with a default SSID. Edit that row so it is **identical to GW-AP's**:

| Field | Value |
|---|---|
| SSID | `Bobcat-Home` |
| Password (WPA2 PSK) | `GoBobcats2026` |
| Band | Both |

Leave every other column on that row exactly as it came, leave both radios enabled at **Normal** power, and press **Apply**.

**The SSID and the password must match GW-AP exactly.** That is what makes this one wireless network with two radios in it instead of two separate networks - and it is what lets a client walk from one end of the house to the other and *roam* between them without reconnecting.

25. Confirm AP2 is live: drag the Laptop to **P7** and run `wifi`. It should now associate. Run `wifi scan` and confirm you can see **two** BSSIDs advertising `Bobcat-Home`.

26. If you picked wrong, that is a result too. Delete AP2, try another drop, and record what happened.

> **Lab Question 5 - Task 6 - Choosing the Drop:** Name the drop you installed AP2 on. Then answer: for **each** of the two drops you did *not* pick, explain specifically why it does not solve the problem - name the distance or the walls involved. Paste the `wifi scan` output from P7 showing both BSSIDs.

## Task 7 - Fix the Channel Plan

You just added a second transmitter to a house that already had one. Both of them shipped on the same channel.

27. With the Laptop at **P1** (living room), run `wifi` and read the whole output carefully. Look for a **Co-channel interference** line, and compare the RSSI to what you recorded at P1 in Task 3.

28. Move the Laptop to **P2** (kitchen) and **P5** (office) and do the same. Record RSSI at all three points with both APs still on channel 6.

29. Double-click **AP2**, open the **SSIDs** tab, and change its channels:
    - **2.4 GHz channel:** pick one from the non-overlapping set `1 / 6 / 11` that GW-AP is not using
    - **5 GHz channel:** pick anything other than 36

    Press **Apply**.

**Capture now - question 8b.** With the channels set, screenshot this **SSIDs** tab showing the SSID, the password, both radios and both channel pickers.

30. Re-measure at **P1**, **P2** and **P5**. The co-channel line should be gone.

| Point | RSSI, both APs on ch 6 | RSSI, AP2 moved off ch 6 | Change |
|:---:|---|---|---|
| P1 | | | |
| P2 | | | |
| P5 | | | |

> **Lab Question 6 - Task 7 - Co-Channel Interference:** Paste your completed table from step 30 and one `wifi` output that shows the co-channel line. Then answer both:
>
> **a.** Adding a second AP on the same channel made some measurements *worse* than having only one AP. Explain the mechanism.
>
> **b.** 2.4 GHz has channels 1 through 11, but only 1, 6 and 11 are considered non-overlapping. Explain why, and state how many APs you could deploy on 2.4 GHz in one building before you are forced to reuse a channel.

## Task 8 - Re-Survey

31. Walk **P1** through **P8** one more time with AP2 installed and on a clean channel. Fill in the after column.

**Capture now - questions 8d and 8e.** At **P7**, save the `wifi` output showing the association through AP2 - that is question 8d. At **P3**, save the `wifi scan` output showing both BSSIDs advertising `Bobcat-Home` - that is question 8e.

| Point | Room | Before: RSSI / bars | After: RSSI / bars | Serving AP now |
|:---:|---|---|---|---|
| P1 | Living Room | | | |
| P2 | Kitchen / Dining | | | |
| P3 | Foyer | | | |
| P4 | Garage | | | |
| P5 | Bedroom 3 / Office | | | |
| P6 | Bedroom 2 | | | |
| P7 | Master Bedroom | | | |
| P8 | Master Bath | | | |

If a point came out **marginal** in Task 3 - sitting right on the -70 dBm edge - carry that word into the before column rather than picking one of the two readings. Watching a marginal cell turn into a solid one is a better result than watching a dead one turn on, because it is the case a designer actually argues about.

32. Turn the **Heatmap** back on and take a second **Save PNG**.

**Capture now - question 8a.** Keep this second heatmap PNG, with both APs and their coverage in frame.

33. From the Laptop at **P7**, confirm the network actually works end to end:
    ```
    dhclient
    ip a
    ping -c 4 192.168.1.254
    ping -c 4 8.8.8.8
    dig example.com
    ```

**Capture now - question 8f.** Save the `ip a`, `ping -c 4 8.8.8.8` and `dig example.com` output from this step.

> **Lab Question 7 - Task 8 - Before and After:** Paste your completed before/after table and both heatmap screenshots. Then answer: the second AP did **not** get a new subnet, a new DHCP scope or a new default gateway. Explain what the second AP does with a frame that arrives on its radio, and why that means the Laptop keeps working without re-addressing when it roams from one AP to the other.

<a id="part-1-evidence"></a>
## Part 1 - As-Built Evidence

Prove it ran. Paste terminal output and capture rows as text, not as a picture of text - your instructor has to be able to read the numbers.

> **Lab Question 8 - Part 1 Evidence:** Upload / paste all of the following. Each one was flagged with a **Capture now** note at the step that produced it, so this question only collects what you already have.
>
> a. **Screenshot** of the canvas with the **Heatmap** on, showing both APs and their coverage
>
> b. **Screenshot** of AP2's **SSIDs** tab showing the SSID, the password, both radios and both channel selections
>
> c. **Screenshot** of the SW1 **Ports** tab showing which port AP2 is plugged into
>
> d. **CLI paste** of `wifi` from the Laptop at **P7**, showing an association through AP2 with its RSSI, band and channel
>
> e. **CLI paste** of `wifi scan` from **P3** (foyer), showing both BSSIDs advertising `Bobcat-Home`
>
> f. **CLI paste** of `ip a`, `ping -c 4 8.8.8.8` and `dig example.com` from the Laptop at **P7**
>
> g. **Captured rows from Sniffer**, copied as text with the header line, showing one complete association including the four EAPOL Key frames

> **Lab Question 9 - Part 1 - Project URL:** In your finished Part 1 project use **&#9776; -> Share -> Generate URL/State**, click **URL**, then **Copy**, and paste the link into the LMS quiz. Paste it on a single line - a URL broken across two lines will not load.

<a id="part-2"></a>

# Part 2 - Enterprise WiFi: Covering a Shop Floor

### ENE Start Point Open a project named **WiFi 2 - Enterprise Coverage**.<br>If you are asked, choose *Open in a new project*.<br>
**[WiFi - Part 2 project in ENE](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACAdQEsAxFhgBSQCcAXBtGwgA7gGcAcqgyQQrDkIYUGAUQT80vAA68W4tAwDCAezBakAcwzx+4zNFrQAbBVoAONwFYSNSAEYAFgD3ADovAE5AgC0RfhNtExwTSwBPKFAIGHgAYyQEMCR7SFBtfIyQAA8oaAB2QPh0yCoaAF94AC8TExQoWlDAwOgI9pAckwBXDS1i0BycFjQNKHd4A15zXhr4XknNLeyQADMWXjRRJBwcKH810RZ+HIALKGpc5ImAE22QLoRZRxrBC9ALwJDaV6jT5oMAsHJoYoAbVALG+cmhYAA+mh3GhAnFUtpZCBeEcTCJqgFHLRGlBnLUvPAniZxPxkOhMEZJEYKP5MQBZFhXETjBAnSwZKH6bR4VLSDlyLk8-wMQXC+CiKBeGkgF4BbXtFFokAYzH+dyfagEomYUnk+CU-weVYgJpO6CM3UstkyTncqiYgAySH4TxsYxMYpYEpKUvEMqQct9iv90AYwdD4c1AQZTK1tENIFRmFN1FqOWEtkJxLtFJugWoLrd0H8by9rPZxOctAoJEjmK4Z3E9lykfFkvgn2lsvlXZ7fYQ3CHI7ENw9eapXkLxfRMMxXmc+H81prZLrOdzrqgtXoTO9ncwTDQOGhW1HUZjwFG2e1G4NsCNEs9wZJBaBPW0zwdG5akbWlIAiWD2x9BUQCMCYzkxAB5cwEBFMdownE1p0TWdOXQwxsKWERs38dddTXLcAKLY1TSidwjnAuRSQAK3PfxalbODWzo5kO2TEAiAQT4JhyfgWH7AAJNAQy0TEACU2ExSQTH0cNRXHEoQG41AUBYBBPxASMoH4XgJjQeAyn4fZcLkHJTnmcMwyQKdzL6WxKi4ExRC0GpWjjBMkxQyTpNk+TFyUlTeAYDSGG03TqJqET823Fi93wMtw34atMHmSZvigyBnHcJsVhdUTkOJNhdg0RY3wjD8KmlIhjSOZq5K0ChNhYP4RBQJAckwLxoEgLxgnoSBqGoSBBkgWhj0nBE5OQOTIyRUAHzkTCnnkhgAFUEBYTZxAeVIGAAEUkMh1qLCE5GE0IaC8UIIlCBkRHWWF4SRE0EHsABdQsDpAI6TvOy6Zhu+7HsrF7MHez6PvoAZnoBuEESgREQfByHxMsbpLBwNBQnGXp4BYV6QDCJnQncf6tEB-HIEJp4nIhSdQf+8QXghpioc+UHQjJlJKZEenMGZwIBjZjY8eBnn+D5onBeFkmUNKr4jjwM5qZ6WWGf8UILat5WObV3mRHFldhx10XxLQSpUBlKmabNzAEMt9xFZbZxQmofE1nZ1WCd1e3+adoWQAhkWQDwfBn0C4oxiWfYQByoCsU+FxypAIqbS4vYQoqmDPSaFwdXqqG1Oe-SCMMsz9iOcbOdANBQzAwzoXEHI9G0HaXPkABBSQGAACiayN+t4ABKf7+BDOFOoZ+oBn6GhoAD0aigAawcLwvo9c+z9CMDRm80yEFO16bLs+AxomuQppmubaAWpaVqcXO8Be5PGPAPBEw96Zj3lk4S2ABFBgz8EBHwQSYBgZAmDPTvmZR+1lbL2XAHgBA6gCCUzRM-fBKATDQkwIgk+8BtrwygBECIr9xqTWmrNVaP9FrLTmlaUYwCrb91KHwbOmBBEiDAIQkgVgbg6kHhA0ecVMCYTYGwIgRhVCr3Xu-FE5taj70cJbXes1D7iBPnIC+H0r5WJvmCT498cGQHIaw9+IBP6cPmqoZwkAABC7hICqFZgI0MFtHAVDKGcZYcgJHwCkfkGRMZAQmnASPKBcgADip1VBkBINouSujUZvQMZjUpHpw4gDGuY0+l9anX0ASALBD8n54Ncewr+XDloBKML4mA+IQkgO+hECJojokgFiQQhJsj4IsJSUPNJyi5D8gyfyEgs8GHmBXmsNeBTN5oxKUY5h1iKlVIsSAKxFyr52MaQ47BLSX6VLYR-Dh39IC1FUG8patBai51GKyHRakK57WYrafwFBoQcQ2qyMy68rJyH6Ai6+AB6MC9D3b8AUgkTA29Ai72oPvY8rQwb0JDBUJYJC0BkNaSSCYlNgU7hJGC7aToRC2UppICYKA04HCdPAPY+BJhSUkh3Lu4i+7-UmLweEkhe6iBMLwM5-FDH9CdMi6AFSbL5HEHgdJjzxAAEc7K8G8hgPOXEmUhnCTsWlaAOVcpCjAHU-LBWfGFVoTu8IxVPFRSAcQkrpWyvlYqg5u8EVIvVXEY1oMdWLL1Yaiw1CzWMooNtZhrKbV2u5a8J1Ex+ACqmK66YpJRUxPFWsf1trA0Kv2cqoZaqNVRu1bC8eVT43GsTcnT4TwcjaDIOzB1PdkD4FIbgh5iQkj0o9cSQRxiRDkuHZS0d+DxATHwP8fgNbSmqtoOGipEKkC0v4BklSFwmggCVVukxe7QZ9o2A689+KPrUC+j9P6cdb2bGEG9R9GNqTYxEJTIoaA7roWbX29+0Bqq3hND0JAZlSJyHGugUIyQ8jXAct0HAZA14CE3UY1VTofXjpwOoY0F78MqrTduKdXqwk+vnSO5x1KV1rt7nh0N9aHZoE7oe49mhT3sbKaY99-aDgPsMc+76v0vAOxvaJr94mn3nyxoEZ6gGDAgeNWPcDrxuzyNg-B0mdlWShCQ1TVDlwRDEew3wDdxTa1GO1FZzDpHBNGI9DfCGt9PiFAQPCKlDzU7pxZCVbOlciyijIGh2Q-RAhJtNEcfwXgJpVjLr6+4jwXhV2SU0Rs9d7ziXQc3fCFlEgCGKOqjDAhTAdUMqA0AlDqFyFoSIDZshmFgiuEFRdiH1RzMUbqkgalTqSAANIoOSiqCRowv0NaocSFrJK5LmCYbMy4yRgrGnW1x+ZkDY1DZG+N+IDAJ5cAoIGTCvjfEAE0GlWkMo1hbtkkGtfXitmZnWNs9caX1hRCy4UgAO2Nibp2KCqLYIS+A+JDLxJcry-r-3x5kDUgANQoOowMWjRgyZh4QuRUKBuxq4DyCeORZINOcBUWH+OEd7YB8TigZBjoQlGD8sBu2lEA-jKI5QDAhYJAYJ8XY2gTsNNZuzwnXPImGBUPzkXQuBe+IacMiXiPMDc7OLzuXgvhfGAaSy1XdPx4a5l3z5k8vdd3V+aMILOAM6haLbLSL0W+jhHi3uFsgRCCpeJOIDLzxzyBHcDXLU0A4BIShqDi7V3bvvgMqAI+ZktuazK3YGoOpU81fj+M8VD35s0Oe3QxAb32tra65tzA22Cdq+a4XibRWGDaGEGFNY11PjAsj0YfkqgKBGEwmpLgVnqlyFJ+gUwOgACEjgXCSLxwEAsrsUITy7z3rJOS8kOWH2IZ8NM0DQDM7P8ojqiXwHwMOBlTg+kLVqJACe-gFpsHghqgK3WDhtjTuNXaxCF0Bfwc8fI-w1woIIA+A+QnwOOg6FKv+LeNyvm-mS6uABAwWmc8IjuVW-AGcDwcUswOe3qFQlIuKcEOobeC2WKMBcIkYUWlwMWbuTEDKpouK1ASAnE6WDwAeFUXg8ObotAz6d4YkS+Z24OxWtWCeSeleKe8qaejq6BWercPcuec2TWJcher2y2pen23WW2v2qSRuBeUwyCx2De2g-CfybeHe4ky+3eve-eg+m+Zyo+aA4+2gU+TglOcSc+ToJ+IB5+xol+UQ8Ed0y000EQvSEQPy-kgUwUb+p+ykoo4g3+jGLiIBYBEB4yQ6iR1K-+CAgBUAgwMB3kcBPWSRtu9urkYWbUqemBY8OBwCwiVQrwIeq0awqIpBLOowFBCAVBMsq0tBgEu4WIXgRwwwLBAM4WlI7gEQjR1A8ODchWqO6ORAmOeEIhjybiHiryPCK0LKr8+e6I3amsuMQMFQ6s9y+CjsUAncOABgreeo5Cow4wyQYmlgZwVEowlRLIWBu0ZKdRlI0xcE7gxBLRmAAqTkpsMBJRIWzWWKdMzu1Bruzg7uWItQaA5oLB8wiwywFUYe4eTQBi+W-BxIDOpO5Ocechqx7Sni3CPiE8vSNJo0uxJo+xeEjxwJOAdkDSHRXRNBDIiJmIEQnw3yaJCwYiFUzgXBNwdAdUBWKEDOTOcspJFkb8FJrybAN+viS0bAPqj2JYTJo4LJcgw67J7RsJ3R-QPJdBuUWI+A+ARwbhJcxUrkwpmJ9RC03YcEtQN4fBDUmAwYo80J7U2eSpzyHS80zgwQ9I8EbA9JShXaPaIgR8CAQUCAMq-AcqCqwKPhmAlhPefeA+Q+9hOQY+8qzh0+lOXhDx8qmAqQz4G2HJJpNBCJFp+cmInwSAaAMmPuJUTpG6WJBicEU0+J3pmSxm-AFAXAzI-wyxgZTy7iLynS-gPiqgXydp2pexcZ8ACZSZKZaZR8GZbeWZK+FAa+uS+ZmAwUOAu+++hZpqxKEY+plkUa1gdZlBLuPR5pfRKSWIRw-JGqDpYw3ZfE0xOoTQExnosxKEMiC6o5TO-pLcipM56xnSQSkA7gPitQUZOxMZupIAm5ogyZVau5BMoAmZI+h5ZACkmEthIA2gW+MF2gbAyQ8qLhM+5ZSQlZcg2g6EXsz5nRr5-QjZH5powwOQVonZjpGJPZLpC5we-ZnpEe4kCk-IRAbgwh05axc580E8EQbyPijY0ZxIsZmsuF+FqZQae5DK2ZvYmEmEgYZAp5cgfYSQKZzFZZt5FZYmZw3wxpL5cJb5jEgle4Qe+AKMpcxI6JIpUldcQkQQYF0pxIJA1lgYve3IKMcFFQQZs5IZP8EQi5E8lUGFlSDJhl8ZiZeF25ZlRFvq+5pFVhCVNldldhmAjlOAzlpZucblbFHli63lvFvlZp-lIK-RmI9ISAz0oVXZElfEkGjRrYgQsVBJmAVB2RA0d0JgOQReaVD2CFGlP8DIgSP8we+lOp65OFpVJlO55lxoll5FlF9lIAdFDF3QvALl7Vep7F1FXFMsPVXJruPJt5CwSC9KxoOAFAFwuEYIFQGIeM3UzZ+UyJzmuGMS1yhAYCHMMNQ1hczgxcqeXqN8SaINi2jSkNMI0NlpLZRcCNdmuBkOIBxNaNZNiWyWlNaMDS9wnwoYdIb1Ymw640J8+NFA4IyQ1p6QENqNpNzZnu3u1FkhuNDSKNoAUN8I6Nn5mIjNKW0tiN5yvyTZcgIN4IJgRwiWIgzBYtStZNjBzB6Bstow8tn54tQ1atzNcgJhOtKcFA4gGwxtdN9tKtgxwxVtSNct3tZtzZjtAdIA-S-N2geQZOklJtCtJNIdQ1yJqJ4daAyNwdaAytCWSW6tONH82tH5IN0dQs8pRNptWdZN-JgpadGdFd2de4YdGtVNZZ-N9wJwFAeAfpms8ddtSdKt1ptpTt4yddCd9NzZFtw9NNRQfqhSJFIAlluZVFNFBZRZk+bVcSWgLAJwRReCLeRdoN29LAFAlgI5Xt9dZNrZ7Zw96dQdF9EtQQUt+d56DSM9a1FQ89llx5G+1FW+55l5B+m9egO9v+p+YBk0vyt5fwnMyIg1vwmI0AaA3GfEv4V4MAqD2Y+KYFuR0GtuPpJgwtzJ711Z5eAGSBdukJJcCQnd3GkltumEhtBgdmCAtKOAuAa1R8u9dkSaHQmIgQnw1CFUgQl4tcGDNQqDeoYenoeDioY4WgSwnqXNrJ7JiBacFDmc8Q2gNDRwdD5DDDRwTDUALDVw7D61XDaAPDw1ZOxcBBIjuRl42YHmG4-E0j5DmAakaA8InO4Nd5xDNZQUZDajpRVDWjlMOjgTz4+jhjkAxjbDKcHD5jlj7g1p6tlIBijRTjq46D9cmUrjajxAd0bADASKaComyU3QtMvjTxxqItKc5DwTmjFAeglgPMETOAUTbGMTrDpjnD0BrtvDSAgzUtaTdETQwjnojjEj4jOoMjIAviZwSAyCgKpsSjcg8q+QT5qjyBNC1DYTujajHTzD3T8TZjfTH5vDOQzCltUlqDTQzgYjM0l4eo4zWzQB0MRIi4+jeMRD3NbJ4YEJGjuztDbThzRjxzqGvTS6ljOIEx546T7pdEkzOTy0uDbjcgg4l0KkDAXzRxqzH1OgMsrzDTQL4TrzoLXTJjJzkLTG3D-TZo7gtQrMFUSWwFNwtEEzKwWU8+MzaLqE8qegnwlZeLzxSDPjALOzoTwLZLjDnTsTPTiTdLZY9IKDrLVIiLuTG4Ujrz7jm0uwPQK47lNCyk6GdTQTlDjTezILMrRzlLELCr5z+49zdpvxdjarHLjqyLWrprz4i18QxqmzVTmAzxiYbTxLkrpL3r7T1rYLtrCTZzcDvDDIc154XgrrtE6rKLnrdEszcp2g2gZklg2Lht3zwrLxYr9T5rJL+zkT0bFLcTdr8bDKvDUQYc54YRGTDzrY0GeotEqL+TcgdFDAj1QrgbcgwbtT4rUJWjzTrT0rBjsr4LcbULdL+UNAfE3yHbOoSLmrqDszzVxgegUthrHFn1-zFbgL4b1bUb87Nr9bS7NLFjdLhctEfEEQ0GuW0GmD3b2aPL-bIAPA7cDAvi3QHNeL+bL2RLlbl7VrN7Mbd7pzy7DriWa0541IqrToDzdQ2DC0fbPrsjKAugCIfqSUJTIGrIPzmAnFBLZ7ZrF72jV75LcrVLiTt5mglQUhsDDK-AmIqFb754z6qrYetwJc6KBTRTJT-IhTvOTcsAaCGCDAYBCCYYDA7s+gW0hbBtJw8IJ2XA4gDACw5gDAYYxsAAOp0fJ6nnp7ULyIwDzibjrgkHp89hNpmGbgLhcFcKECIGSBoGQMNLIIJD9tGOPJaxqK8ItEmtx0gKm5ClJWtG2E0F4KhbYKJwOxRVwEOxdv3rzomQwPcGcHSnp+MJsFYIYDkOhFEvwDgKkKEMwKcJSg5zRQwAs88Ep4YMFKyG5yLh5zgF5-AD5-wH5x0AF7UJ1sF5gKF1k8+tAJF5iDkIEM4OGI6LczcNqDqGx1TVyZAAwJGIYCcP8AwM8aiHzoajzgALxKARsDdDcBdtiXDje63AuzdoDPo2M1AAlwS4qegbeYCIhPRgzecLw3cSljeWAhdPeu3cezWpNahVRwTTEug-dyB-fQAA-9dA-+cg9Bdg8TcQ8fncf4rUDDOvARA4krBnwpfse-dkDUBo-HAY-DdY-3c4+PfhOzecH77njB6zJNBhGzJI8gB-eBB0-XeY8BB3cLAs8px49wPcc3j+DDJVxDBCTDDh4C9-deAi8M+3eg-g9s+Q88dHAeB8TSXw90CU9U1-fOBa++di+BfM968bqzfeRHDhFxdw9oMwTrepeC9kC1A2+Dd28S8PfS-6-49zfwjOs3Bhlk8ovfc+9-fuAB-A-i+6+49h+y-Yj4DgF8Rik1QoUfcidU-I9kARDJ9B9p+s9O8G-+D4Dzcm-mhCR0Dx-F++9Ojl+M+p-Y+O+ALh9MH5Soe0Ae+4kU9F+W9PT+Ad86-d-p-V-h+RBIAoyUiOCk-RWj-q9PSo+A+2+d-2+S899eE9dA1nnrYIO0BG-n2gDLeCf-i02GSOjVRwQeY20Qt3Qo20SsL7AsCWauSRjDy9ympXaPXTENQCOCfBYuvdB-vn2f6n58CuRRCKIwXwgFX+KNcPGNC-4-8QAFMGer3zgbACvAnjcMJAPgHQDb+ttSkFNE3Yv8OGb-NcJ-y3qYDRQ--TQLgIZTADagnwbPpfxdKUCn+ZAuAZVFdYwDkBNA1AfQL0CYDsBw4VgcaGAERAY63AykPSCoGwD7+EpFbtk2oHrVaBVIcQd-zeZMCzgLApNMAOtIRApaxA8XhoOEHkD6wQgsgSgJ+DoCGBbzKQfYBMGn9Wy7ga5pYKCD2CkBtggIHpj4EBDHBugx5BgIMF-8jBgAj8sAO-K1BFe5dK-tH3fbTMbaAgpVCoJEHaCxBEQlwUGzwDSCPBVwBBjlSZbJCpK8LNBjYIEFh5-BWgo+DoI-75CJBUQvzDEJkEn9ShQeVNooNW438AhmQjQXQFCGiC6BrQ-QSVGiEACuhcgYAfSAW79D9QqrUYRkLUErDPuDg8YYcGcFtDChOAkoTgB47OBn0ywlllsKGEbCLhnvbYbkImF7Cphv-DobMKOGYhouEaUWikM2G3Crh3wm4dwTuFNC8hjwyQUUPcFADT+83VsOcI0EYc-hNzdDnNTGH3DwhoI9ocwNiF4DT+L3ABF8MRFCRkR6w74cELQYxUURwIh4YlCeHtRMRcwsQKf1ohG18RSgtIQECJGqDvhDIJEUCJ0FoDqRYIw4ZCNKHTFb6LI68HCI5F39-hAnQkbyPf78jIh0wl4cYOFHHDtQOQCAZkNlFkipRgQhcmyPJGNCdBLodEcCT0DrV6RCwo4GnHOGki3QeozIdUIdHyiqRSo54XSLeG4hvI5w50fWH4HXD22coikSaL0GYD8AFovmmqPeGfB5B5woMbqIDHfD6hM1PUWEJaFmiPRnQt4WTmSbLCUxIQ4kS6QLFoNnAHoY0QqLDEYjsx0YtAPgFqA+C6hWHOCGWMYjSjixzYtBsHhDEo1TRAot5hGLhBRi4hjI-AM4CSGWCSxIFJMR2LTZpidhGY-scqM9HRimCSXZYQmMQFFjKQm468OaRyGUi0RS4rMa8OjGRBhGG411h6TbGBDdxKFcsafjCENBJhmAuVFQitGn9GW1AO0pYLvHuAHx7YncWmzWGPiFxiogoSeNVEjjShYRD0JeJmogTAJTCOcQBOHQ7C+x7okApGI-GlCxxQQeCYSNQkCC7xRo0CaiMXGYTDBp46CccPAI8FlhLzGoTONsaNEz4SAzMSaF4CpAeuOE44UcFAEoxLBjEu5kRI2HCS6Qt-DiULm4nbY3hNAFEgxNdbjNtx14UZvYzbFSSuJPEt4UMAFLLC-RmgzkS6QMkCdRgmkmScKDeFikbS+ktSQtGYmqSpi1UCsbkSrFnlugXlaMQCTbK2SnJ7gFSW8jsnKS3J6ILSbJOjERBvyxcSwQZOClITApjRdJmZOPGcSLJ1wN4WnHcDq0YpQU-cbeKUn7jzJ2k6MQI1qAWDhhqre5giIIJsiqpyUzCdJOKk0TVaOQZwI2LEmus6pRkigZ1MkkpTGp4U5qdAByCRBlhVUlsQ5ISkTT2J-UsKZZOjFe4g8vkhFjeOIlXiAJRUwadiNKFtSywy0z3qJK5F2T-A7LeqRBNSlNTtpxwiYjPnFFTSuxh0l0n+I2mzS0pvE94e4CSz7Teej0oCY0VJ4aTXpl0tgVCJvAVIcpM1JwKtI2EkSoZZ0-YaFLelvD2y-E2Eeh1OndTXgx0jGS+LeYDT5pzUpLHvgYmGicZgQ8aWSJxmbSCZV0kAfw0wQCCDJJ036SsFJkvSGpc09KWeOoA5AfUlggEujJZkoUEBbLVCU+JCliAPJ70gxEgC1EbD3AIsgIGTLWkzUqZQMraSDJgkK8iBFUlXkLM7HNh2Z50-GVzOan4APA0UuoWmykYBTpisfdNjePFm4z3J74nMa72ykCC7Zes6Gd8ORHez4ZNIk2e9KQaHgGJcIm2ZjK6T58HZLk5aBLLfGeTCZ7Zdqb7Mf5kiI58U5Qf7IllBy3h1AT4IEAnGMzjpGc-KTNQznUzTZtM5LHpTullhy5Qs+ucGIDmYDc50YsqXUGWGpsG5PsngXOL6kcykZEU0aj+MyEbtCxkcp0K6zW6xyKJ50qiVBNpn4A32HZSoY6HHloMZ5k8rBv2XoCzzwJCM2kTWOamfBagRwcGdqLsm1DrhO8tBvXP3kSyF5WIzWXxMW6iU15EpOyffO3lBSxZOw58RxITnvSi4gky+Y0SGC9zHQt8xLnvLImHi55h8p+e9Lmo5AGZgYtkYhP1FvtVWEC2OW6UjaYAEoYAW6NhiQZVyX5w1L3HzMyHYLPuQshXmyLiloTURu7XlqQufD3Qnq70hWZFPjGMK8pNC2qbAoPE6D8FszIhSQs0A+s3hi-XEHwtWHCLAhYeDBYorCFiLeWEitBFIvIWyCoR-ES2RsOUUKLqpmUIRT2LpC-s8OIATRewp0XdDjh6dZwB7PQWVTFFTYsxXgssVvMbF2i96Rh3KmGL6A6HWgJNLQ5r9zFR4yiTMMXkULoA58lOcWKCXhKApYS9Oaov-nxypZOkl7kXMCWGjqQKSpJWSNMlwLmhB8mkUgqsmFwKhk4opYCJMUwADZciV0ZEvnnRLn5ui0oVlP4j5i6l6ghpVOP6UPznZkEjpfYveHmzR51wtbv2Umkst0ZLShBRUvaXvTLmRwVeb4JmWUy5l3Y5JaUsrEjKj5rw28gUXyDwEH2DkJ4KkGuhoYfqD7MKEAA)**<br>
*Tip: **Ctrl+click** (**Cmd+click** on a Mac) or middle-click the link so it opens in a new tab and these instructions stay put.*

## Part 2 Situation

Acme Manufacturing runs a 170 by 96 foot building: a finished office wing on the west end and an open high-bay shop on the east end, separated by a tilt-up **concrete** demising wall.

The office has WiFi. A previous integrator put two APs in the office wing and did a competent job: `ACME-CORP` covers the staff, and the lobby AP also advertises `ACME-GUEST` for visitors, dumped onto its own VLAN so guests never touch the corporate network.

**The shop floor has no wireless at all.** It never needed it - until the company bought networked machine tools and put barcode scanners on the shipping carts. Now two different populations need to get on the air out there, and management is explicit that they must not share a network:

- **Shop employees** - handhelds, tablets, a laptop at the supervisor's desk. These people need the Internet and the file server.
- **Shop equipment** - machine HMIs, tool controllers, the dock scanner. These are appliances that talk to a handful of internal systems and should never sit in the same broadcast domain as a web browser.

Your job is to survey the shop, design coverage for it, design addressing for the two new networks, and build the whole thing.

![Part 2 floor plan](./images/wifi-part2-floorplan.png)

### What the starter project already contains

| Device | Configuration | Left for you |
|---|---|---|
| **Frontier** (cloud) | business ISP, `74.40.232.0/24`, gateway `74.40.232.1` | nothing |
| **R1** (router, in the IDF) | `eth0` = `74.40.232.18/24` + default route; `eth1` is an 802.1Q **trunk**, native VLAN 99, with subinterfaces `eth1.10`, `eth1.20`, `eth1.99` already addressed; NAT and DHCP running for VLANs 10 and 20 | **two new subinterfaces, two new DHCP pools, two new NAT rules** |
| **SW1** (24-port switch, in the IDF) | port 1 trunk to R1, ports 2-3 trunk to the office APs, ports 4-6 access VLAN 10; **ports 7-10 are spare drops already pulled out to the shop wall** | **the trunk configuration on the shop ports** |
| **AP-LOBBY** | `ACME-CORP` (VLAN 10) + `ACME-GUEST` (VLAN 20); 2.4 GHz ch 1, 5 GHz ch 36 | nothing |
| **AP-OFF1** | `ACME-CORP` (VLAN 10); 2.4 GHz ch 6, 5 GHz ch 44 | nothing |
| **SRV-FILE**, **PC-Acct**, **PC-Ship** | wired, VLAN 10, DHCP | nothing |
| **Laptop** | your survey meter, knows `ACME-CORP` | move it constantly |
| **Guest-Phone** | in the lobby, knows `ACME-GUEST` | nothing |
| **Tablet-Shop**, **Scanner-Dock** | out on the shop floor, already configured for `ACME-SHOP` | build them a network |
| **HMI-01**, **TOOL-CNC2** | machine controllers on the shop floor, already configured for `ACME-TOOLS` | build them a network |

**The four shop endpoints already carry the credentials for the SSIDs you have not built yet.** The moment a correctly named and correctly keyed AP comes up in range, they will join on their own. That is deliberate - it is how a real fleet of pre-staged handhelds and machine controllers behaves, and it means a typo in an SSID shows up as "nothing joined" rather than as a silent partial success.

### What is out there in the shop

The shop is not empty space. Working east from the demising wall:

- a **tool crib** with cinder-block walls
- **steel pallet racking**, loaded, running north-south down the middle of the floor and then turning east - it blocks like a concrete wall because it effectively is one
- four **machine tools** in steel enclosures (two CNCs, a weld cell, a cure oven) and a **60-ton press** - each one casts an RF shadow away from whatever AP is illuminating it
- a sealed **paint booth** in the northeast corner, block on all four sides
- a **compressor / dust collection room** in the southeast corner, also block
- an **induction heater** near the dock, which is not an obstruction at all: it is a **broadband noise source**. Nothing you do with transmit power will punch through it. The only fix is to put an AP where the clients are, on the near side of it.

### Existing addressing (do not change it)

The office block is what the previous integrator installed. You are extending it, not re-addressing it.

| Network | VLAN | Subnet | Gateway (R1) | DHCP pool |
|---|:---:|---|---|---|
| OFFICE | 10 | `172.20.10.0/24` | `172.20.10.254` (`eth1.10`) | `.100` - `.199` |
| GUEST | 20 | `172.20.20.0/24` | `172.20.20.254` (`eth1.20`) | `.50` - `.250` |
| MGMT (native) | 99 | `172.20.99.0/24` | `172.20.99.254` (`eth1.99`) | none |
| WAN | - | `74.40.232.0/24` | `74.40.232.1` | R1 `eth0` = `74.40.232.18` |

### Wireless credentials for Part 2

Use these exactly. The pre-staged shop endpoints will not join anything else.

| SSID | Password (WPA2 PSK) | VLAN | Who uses it |
|---|---|:---:|---|
| `ACME-CORP` | `AcmeCorp!2026` | 10 | office staff (already built) |
| `ACME-GUEST` | `welcome2acme` | 20 | lobby visitors (already built) |
| `ACME-SHOP` | `ShopFloor!2026` | **30** | shop employees - **you build this** |
| `ACME-TOOLS` | `ToolNet!2026` | **40** | shop equipment - **you build this** |

<a id="part-2-pre-lab"></a>
## Part 2 - Design (Pre-Lab)

Do this before you touch the emulator. You are designing two new networks and a radio plan.

### Lab Network Conventions (aka Local Best Practices) These conventions MUST be used for IP address assignment. They have been in effect for all assignments for the entire semester.
- **A.** Default Gateway (Router) will use the last usable address in the IP Network
- **B.** All other statically assigned IPs (including other routers that are not the default gateway) start at the beginning of the range
- **C.** DHCP pools sit between the statically addressed clients and the Default Gateway
- **D.** Unless stated otherwise use the following DNS name servers: `132.235.9.75`, `132.235.200.41`

### Step 1 - Address the two new shop networks

34. Complete the IP grid below.
    - Access <https://www.its.ohio.edu/randonet> and generate a random **PRIVATE** network number (make sure NOT to overlap the existing private IPs)
    - Use a **/23** mask for the random network
    - Both new shop networks come out of that single /23:
      - **SHOP-TOOLS** (VLAN 40): 220 devices + 15% growth (round up)
      - **SHOP-STAFF** (VLAN 30): 100 devices + 20% growth (round up)
    - Network sizes must be minimized (do not use a /24 if a /25 will do)
    - Allocate the **larger** network first, then the smaller
    - DHCP pool sizes should be configured for the current number of hosts plus the growth
    - Follow all other course conventions for gateway selection and DHCP pool locations
    - **HINT:** A /23 holds 512 addresses. Add up what the two networks need before you start assigning.

| Name | VLAN | Interface | Address / Mask |
|---|:---:|---|---|
| RandoNet /23 | | | |
| SHOP-TOOLS Network | 40 | | |
| SHOP-STAFF Network | 30 | | |
| | | | |
| **SHOP-TOOLS Network** | 40 | | |
| First usable | | | |
| DHCP Pool Start | | | |
| DHCP Pool Stop | | | |
| R1 (SHOP-TOOLS gateway) | 40 | `eth1.40` | |
| | | | |
| **SHOP-STAFF Network** | 30 | | |
| First usable | | | |
| DHCP Pool Start | | | |
| DHCP Pool Stop | | | |
| R1 (SHOP-STAFF gateway) | 30 | `eth1.30` | |
| | | | |
| **Already built - for reference** | | | |
| R1 (OFFICE gateway) | 10 | `eth1.10` | `172.20.10.254/24` |
| R1 (GUEST gateway) | 20 | `eth1.20` | `172.20.20.254/24` |
| R1 (MGMT gateway) | 99 (native) | `eth1.99` | `172.20.99.254/24` |
| R1 WAN | | `eth0` | `74.40.232.18/24` |

### Step 2 - Plan the radio coverage

35. Using the floor plan image above, plan the shop APs **on paper first** (virtual paper is OK). You have four spare wired drops (SW1 ports 7-10), so you may deploy up to four APs. Decide:
    - how many APs you actually need
    - roughly where each one goes, in feet from the northwest corner of the building
    - a 2.4 GHz channel and a 5 GHz channel for each one
    - a transmit power for each one

    Things to reason about before you place anything:
    - At Normal transmit power an AP holds a usable 2-bar cell out to roughly **50 feet** in clear air. Walls cut that hard.
    - The steel racking runs down the middle of the floor. An AP on one side of it does not serve the other side.
    - The tool crib, the paint booth and the compressor room are block boxes. Anything inside one needs either its own AP or line of sight through the doorway.
    - The induction heater near the dock cannot be overcome with power.
    - Only **1 / 6 / 11** are non-overlapping on 2.4 GHz. If you need more than three APs, one channel gets reused - so put the reused pair as far apart as you can.

36. Sketch or tabulate your plan:

| AP | Location (ft from NW corner) | 2.4 GHz ch | 5 GHz ch | TX power | SW1 port | What it covers |
|---|---|:---:|:---:|---|:---:|---|
| AP-SHOP1 | | | | | | |
| AP-SHOP2 | | | | | | |
| AP-SHOP3 | | | | | | |
| AP-SHOP4 | | | | | | |

### Lab Report Questions (Pre-Lab)

> **Lab Question 10 - Part 2 Pre-Lab - IP Grid:** Into the LMS quiz paste your completed IP grid from step 34, including the RandoNet /23 you generated, both network numbers with masks, both DHCP pool boundaries, and both gateway addresses. Then answer: which of the two networks did you have to allocate first, and what would have gone wrong if you had allocated them in the other order?

> **Lab Question 11 - Part 2 Pre-Lab - Radio Plan:** Paste your completed AP table from step 36. Then answer both:
>
> **a.** Justify your AP count. Name the specific obstruction on the floor plan that forced you to add each AP after the first one.
>
> **b.** You have two SSIDs to deploy in the shop, on two different VLANs. Explain why that does **not** require two sets of APs.

## Task 9 - Baseline: Prove the Shop Is Dark

37. Open the Part 2 project in ENE if you have not already (link is above). Confirm the **Advanced**, **Heatmap** and **Scale** badges are showing.

38. Verify the office side works. Drag the **Laptop** to **S1**, **S3** and **S5** in turn, and at each one run:
    ```
    wifi
    ```
    Then from **S3**, confirm it is a real network:
    ```
    ip a
    ping -c 4 172.20.10.254
    ping -c 4 8.8.8.8
    ```

39. Now walk the Laptop into the shop. Visit **S6** through **S12** and at each one run **both** `wifi` and `wifi scan`. Record what you get.

| Point | Location | RSSI (dBm) | Bars | `wifi scan` result |
|:---:|---|---|:---:|---|
| S6 | Tool Crib | | | |
| S7 | Shop - west aisle | | | |
| S8 | Shop - north bay | | | |
| S9 | Shop - center bay | | | |
| S10 | Shop - south aisle | | | |
| S11 | Shop - far east aisle | | | |
| S12 | Compressor room | | | |

40. Turn on the **Heatmap** and take a **Save PNG**. This is your "before" picture and it is part of the deliverable.

**Capture now - question 17a, the first of its two screenshots.** Question 17a wants a "before" and an "after" heatmap side by side; this is the "before". It is the one screenshot in this lab you cannot go back for - the moment you light up the first shop AP it is gone forever.

> **Lab Question 12 - Task 9 - Baseline:** Paste your completed table from step 39 and upload the "before" heatmap. Then answer: **S7** sits only about ten feet inside the shop, just past the personnel door, and the nearest office AP is roughly 45 feet away - the edge of a normal-power cell in clear air. Explain why the reading there is not a marginal 2 bars but nothing at all, and name the single building element most responsible.

## Task 10 - Build the Two New Networks on R1

Wireless clients still need addresses, gateways and a way out. Build the Layer 3 side first, so that when the radios come up there is something for the clients to get a lease from.

41. Double-click **R1** and stay on the **Interfaces** tab. Expand **eth1** - it is already a trunk with native VLAN 99 and allowed `all`, and it already carries three subinterfaces.

42. Add **two** subinterfaces with **+ Add subinterface**, then expand each and configure it from your IP grid. Each row needs a **VLAN tag**, a **Description**, an address (**IP / CIDR** plus **Mask (or prefix)**), and **NIC up**.

| Subinterface | VLAN tag | Address | Description |
|---|:---:|---|---|
| `eth1.30` | 30 | SHOP-STAFF gateway | SHOP-STAFF |
| `eth1.40` | 40 | SHOP-TOOLS gateway | SHOP-TOOLS |

**Note:** `eth1` itself has no IP address and is not getting one. A trunk physical interface carries tagged frames; the gateway addresses live on the subinterfaces.

43. Open the **NAT** tab and add **two** source rules - one for each new network, outbound interface `eth0` - so the shop can reach the Internet.

44. Open the **Services** tab, expand **DHCPv4 server**, and add **two** pools, one per new subinterface. Each pool needs the interface, the subnet, the default gateway, the pool start and stop from your grid, and both DNS servers (`132.235.9.75`, `132.235.200.41`).

    Press **Apply**, then expand **Diagnostics** and run:
    ```
    show ip route
    ```

**Capture now - questions 17b and 17e.** Screenshot the **Interfaces** tab with `eth1` and all five subinterfaces expanded far enough to show each VLAN tag and address - that is question 17b. Save the `show ip route` output - that is question 17e.

> **Lab Question 13 - Task 10 - Router on a Stick:** Paste the `show ip route` output from R1. Then answer: R1 now has a gateway address on five interior networks. How many **physical** Ethernet ports are carrying all five, and what field in the frame keeps them apart?

## Task 11 - Trunk the Shop Switch Ports

45. Double-click **SW1** and open the **Ports** tab. Ports 7 through 10 are the spare drops to the shop wall, and they are currently plain access ports in VLAN 1. Change every port you intend to plug a shop AP into:

| Port | Mode | VLAN | Allowed | Native | Description |
|:---:|:---:|:---:|:---:|:---:|---|
| 7 | trunk | - | `all` | `99` | TRUNK to shop AP |
| 8 | trunk | - | `all` | `99` | TRUNK to shop AP |
| 9 | trunk | - | `all` | `99` | TRUNK to shop AP |
| 10 | trunk | - | `all` | `99` | TRUNK to shop AP |

Press **Apply**.

**Capture now - question 17c.** Screenshot the **Ports** tab showing every port with its Mode, VLAN, Allowed and Native values.

46. **Why a trunk and not an access port?** Each shop AP is going to carry two VLANs - 30 and 40 - out of one Ethernet cable. An access port can only put one VLAN on the wire. This is the same 802.1Q trunk you built in the Tunnels lab, just with a radio on the far end instead of a router.

## Task 12 - Place and Configure the Shop APs

47. Drag a **WiFi AP** out of the Templates palette for each AP in your plan and drop it at the position you worked out in the pre-lab. Use the grid to place them - one fine square is 2 feet.

48. Wire each one: click the AP's **`eth0`** port and drag to its SW1 port (7, 8, 9 or 10).

49. Double-click each shop AP and open the **SSIDs** tab. First set the **wired uplink** in the eth0 row:

| Setting | Value |
|---|---|
| eth0 Mode | **trunk** |
| eth0 Allowed | `all` |
| eth0 Native VLAN | `99` |

50. Still on the **SSIDs** tab, build **two** SSID rows on **every** shop AP - use **Add SSID** to get the second one:

| SSID | Password (WPA2 PSK) | Band | VLAN |
|---|---|---|:---:|
| `ACME-SHOP` | `ShopFloor!2026` | Both | 30 |
| `ACME-TOOLS` | `ToolNet!2026` | Both | 40 |

Delete or overwrite the default `MyNetwork` row. Press **Apply**.

**This is the whole multi-SSID idea in one table.** One radio, one cable, two networks. The VLAN column binds an associated client's traffic to a VLAN tag as it leaves the AP on the trunk - and that tag is what R1 uses to decide which gateway and which DHCP pool the client belongs to.

51. Set each AP's channels and transmit power from your pre-lab plan while you are in this tab.

**Capture now - question 17d.** Screenshot one shop AP's **SSIDs** tab showing both SSIDs with their VLANs, both radios, both channels, and the trunked `eth0` uplink.

## Task 13 - Verify and Tune the Channel Plan

52. Turn on the **Heatmap** and look at the shop. Cycle the **Both bands** badge through 2.4 GHz and 5 GHz.

53. Walk the Laptop to **S7**, **S9** and **S11** and run `wifi` at each. Look specifically for the **Co-channel interference** line.

54. If you see co-channel interference anywhere, fix it: change one of the offending APs to a different channel from `1 / 6 / 11` (and a different 5 GHz channel), **Apply**, and re-measure the same points.

55. If a survey point still will not reach 2 bars after the channels are clean, decide *why* before you reach for the power slider:
    - **Behind a wall or the racking?** Moving the AP will do more than raising its power.
    - **Inside the induction heater's noise radius?** Power will not help at all - the noise floor came up, the signal did not go down. Move an AP closer to that area, on the near side of the heater.
    - **Genuinely just far away in clear air?** *Now* raising transmit power is the right answer.

> **Lab Question 14 - Task 13 - Channel and Power:** Paste one `wifi` output that showed co-channel interference and the same point after you fixed it. Then answer both:
>
> **a.** State your final channel assignment for every AP in the building, office APs included, and confirm that no two APs within range of each other share a 2.4 GHz channel.
>
> **b.** Name one survey point where raising transmit power would **not** have fixed the problem, and explain what you did instead and why.

## Task 14 - Bring the Shop Endpoints Online

56. Look at the canvas. If your SSIDs and passwords are exactly right, **Tablet-Shop**, **Scanner-Dock**, **HMI-01** and **TOOL-CNC2** will have joined on their own - each one draws a wireless link to whichever AP it heard best, and you will see the association handshake animate. Any endpoint still showing a pulsing "searching" halo either has no coverage where it sits or is looking for an SSID you typed differently.

57. Double-click each of the four shop endpoints in turn and run:
    ```
    wifi
    dhclient
    ip a
    ip route
    ```
    (If a device is holding a stale lease, run `dhclient -r` first, then `dhclient` again.)

**Capture now - question 17f.** Save the `wifi` and `ip a` output from all four shop endpoints.

58. Confirm each one landed in the right network:

| Device | SSID it joined | Expected VLAN | Address it received | Gateway |
|---|---|:---:|---|---|
| Tablet-Shop | `ACME-SHOP` | 30 | | |
| Scanner-Dock | `ACME-SHOP` | 30 | | |
| HMI-01 | `ACME-TOOLS` | 40 | | |
| TOOL-CNC2 | `ACME-TOOLS` | 40 | | |

59. From **Tablet-Shop**, confirm the shop can get out:
    ```
    ping -c 4 8.8.8.8
    dig example.com
    ```
    (The toolbar's **Destinations** button lists every Internet host this project can actually reach.)

> **Lab Question 15 - Task 14 - Two Networks, One Radio:** Paste the `ip a` output from all four shop endpoints and your completed table from step 58. Then answer: Tablet-Shop and HMI-01 may well be associated to the *same physical access point*. Explain, frame by frame, how traffic from those two devices ends up in two different IP networks.

## Task 15 - Prove the Separation

A different SSID is not by itself a different network. Show that these really are separate broadcast domains.

60. From **Tablet-Shop** (VLAN 30), run:
    ```
    ip neigh flush
    ping -c 2 <SHOP-STAFF gateway>
    ping -c 2 <HMI-01's address>
    ip neigh
    traceroute <HMI-01's address>
    ```

61. From **Tablet-Shop**, also trace to something on the office network:
    ```
    traceroute 172.20.10.254
    ```

62. Compare against a control: from **Scanner-Dock** (also VLAN 30), `ping` Tablet-Shop and run `ip neigh`.

**Capture now - question 17g.** Save the `traceroute` from Tablet-Shop to HMI-01 (step 60) and the `ping -c 4 8.8.8.8` from Tablet-Shop (step 59).

> **Lab Question 16 - Task 15 - Broadcast Domains:** Paste the `traceroute` from Tablet-Shop to HMI-01 and the `ip neigh` output from step 60. Then answer both:
>
> **a.** Tablet-Shop and HMI-01 might be twenty feet apart and associated to the same AP. What does the hop count prove about where their traffic is forwarded?
>
> **b.** Scanner-Dock's ARP table has an entry for Tablet-Shop. Tablet-Shop's ARP table has no entry for HMI-01 even after pinging it. Explain the difference.

## Task 16 - Final Survey

63. Walk the Laptop through **S6** to **S12** one more time and fill in the after column.

| Point | Location | Before: RSSI / bars | After: RSSI / bars | Serving AP |
|:---:|---|---|---|---|
| S6 | Tool Crib | | | |
| S7 | Shop - west aisle | | | |
| S8 | Shop - north bay | | | |
| S9 | Shop - center bay | | | |
| S10 | Shop - south aisle | | | |
| S11 | Shop - far east aisle | | | |
| S12 | Compressor room | | | |

64. Turn the **Heatmap** on and take your "after" **Save PNG**.

**Capture now - questions 17a and 17h.** Question 17a wants two heatmaps side by side: this "after" PNG plus the "before" PNG you saved at step 40. Question 17h is the completed before/after survey table above.

<a id="part-2-evidence"></a>
## Part 2 - As-Built Evidence

> **Lab Question 17 - Part 2 Evidence:** Upload / paste all of the following. Each one was flagged with a **Capture now** note at the step that produced it, so this question only collects what you already have.
>
> a. **Screenshots** of the canvas with the **Heatmap** on, **before** (from Task 9) and **after**, side by side
>
> b. **Screenshot** of R1's **Interfaces** tab with `eth1` and all five subinterfaces expanded far enough to show each VLAN tag and address
>
> c. **Screenshot** of the SW1 **Ports** tab showing every port with its Mode, VLAN, Allowed and Native values
>
> d. **Screenshot** of one shop AP's **SSIDs** tab showing both SSIDs with their VLANs, both radios, both channels, and the trunked eth0 uplink
>
> e. **CLI paste** of `show ip route` from R1 showing connected routes for all five interior networks plus the WAN
>
> f. **CLI paste** of `wifi` and `ip a` from all four shop endpoints
>
> g. **CLI paste** of `traceroute` from Tablet-Shop to HMI-01, and of `ping -c 4 8.8.8.8` from Tablet-Shop
>
> h. Your completed before/after survey table from Task 16

> **Lab Question 18 - Part 2 - As-Built IP Grid:** Finalize the IP grid you drafted in the pre-lab using the values actually running at the end of the lab. Give R1 one row per adapter - `eth0`, `eth1`, `eth1.10`, `eth1.20`, `eth1.30`, `eth1.40`, `eth1.99` - and carry the VLAN ID on every row. Add a row for each of the four shop endpoints with the address it was leased. Paste it into the LMS quiz. Then answer: name one value that changed from your pre-lab plan, and why.

> **Lab Question 19 - Part 2 - Project URL:** In your finished Part 2 project use **&#9776; -> Share -> Generate URL/State**, click **URL**, then **Copy**, and paste the link into the LMS quiz. It must open the working configuration carrying your own addressing. Paste it on a single line - a URL broken across two lines will not load.