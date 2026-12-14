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
**[WiFi - Part 1 project in ENE](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACAdQEsAxFhgBSQCcAXBgEZsIAO4BnAHKoMkEKw7CGFBgAkA9ugYBhDWDS8kAcwzx+EzNFrQAbBVoAOBwFYSNSC9uehAOi+0AFqi-BoADho4GsYAnlCgEDDwAMZICGBIlpCgYWnxIAAeUI628HGQFACcACwAvvAAXhpaULS+traVLvUgyRoArgj8hlmgyTgsaENQ1fAShga8UELwvAPDS0kgAGYsvGhiSDg4y3NiLPzJABZQcL1R-QAmt40aCHLWcwgopyBIYS8QLxthpbj1HmgwCxkmgsgBtUAsZ7yCFgAD6tmq+FoIRiYTkQJBoiKkCEtmoZSgAHYhBSQFcNBJ+Mh0Jg2P1eMgYaI+ghdsZ4j0xLcXPAbjBRSA8Pg0DguIzMKEAfVEciQKi0Y5qJVtrj8ZhgaD4CTOisQOVoC4qWLGczZGy9mgwnhuSk3vzBfBhZAqZLxZaVSAkZgNUhoI4zCB+HiCYbiTMrZTPLYzQymSyCQBBMLOlhpGGWN18lgC7JCqAuWhi5a+3AEWXyrJAktXfiiaWygDy2228zb2UKUBqviEVJo1Bc1FplRqXSTlWovgn1RnQhcLmqXmojmtfwQ1w0mxATL4bdqgeDKMhaOSo+e5hjmHGA3vg9JtKTQkcjht6ft8jIfFkn4Xh+h+IsPQHFgJDCIg1RgtBgNA8CQBQJBkkwFxoE8apIHod8YGw2gRHgCEmRYZB+BYN54VADNME7K5qIYABVBAWEWCQLhiBgABEpDIEigwBeRaWgXwaBcEdqHEqlqFEeZeChAsoDhdUEEsABdQN6PkRjmLYjiRm4viBOgUQWBEkAxIkidpNkyoFIWaFYVU9StJ0-8QGMZpjBwNBfD6FDLMwRxfDCiKnKUlz4Xpfh+ABUiNIUiQbm02A6K8x4NN8Hzon8iyrIi3xqhKqLlNcyA1NbBLRGywtj1SkB0sy1l5GfJ5tjwfZApaeAQtEkchqExSKtimrEvclK0s8tqQDQApUGdAKgsKzAFxHRxSugMkl2qcqYrcia6uSuYmu09KpXrOUFXaqYNhAC81Q1NBaFsDCH31eQ1n6B7jWWWwq3NKBqEB387TmzR0AAcSYHl3RLfIKI2bZ0Mq0A0H4K4cQHMjkl4SyqLeTAmEzKQGAACkAxCQLAhhUnwfyAEoFP4JAqIwqCrOgUqun8cTqCpUQ0IkABrKx1wkyXLSknEeiQR4UAoliRNptB4DQzmQCwnC8NoAjoCI8yekxq4RFx2F8cJ6iEEwKG0AYAAZMnWfZ6EkasoRKnEskwr8S19o1zJxfkGWpaksO5fgBWlYQFWoDVoOtZ1jc9YNoj5PPOY2Y5gAldZKoRIM1QZdBjDECgIV1UjYSoyibcwNom98WgAHocXgd4Cn4TRud5qSsJHR7NM79n8imAh-ORROgX6fzaOLzBS7QcuKEojvZ-8qQwJlTYhCB9Z8AGBBHiIIZDFR7l5FNjeJAGXgYSkTGxEPEPrO9kdbD9lvW55kIjA0ngImtt5AiwAI79EMArDAtRLqPCuMkMIZAFiGHHsgRmaBp6gXViACIkQF4sEvgSU2QkJ4YKwZAuY-R8DvH7O-H2X8hptz-jXVGc9+DQ3ZgcJA5R6Gf2-gHE6EhkFKVQaHWglRNolSpO0IS9URGLHMuIyRX5pHtHMrgNAmQ0C8Q5G7N4yDOYlGqPQUiWgkAURkHNZevg+C5FEHgnAZA2YCEwF7Bh3994b0cQAURPm4j+vthozmHlnP4jwMj7kwQnbBdYZQ3SbDCc+Sx+q8jIKkAqeESpxK7D2Ps+QSSqMFpUX0M5txf2qKUYGMBtpai8FSb8lRySGywtHfcDIjxK0eI8AqWdVQhmvPvFwhBPoEgkOcS4Nx-qkhcJUJMm45n0ltLpEAZAmBCV5JBHIh5+B6GLKWUA5tQB4wJmEYBdstBoFhgwEhj14BKOOZbU55z5CwwoJmLgNysZRxAPJC2EgrZnIbiiNYYQ+JCBUAwCYUIEDGAYGsFoPR9r-MBS89UoK+LQEhVcI4OB6ZRHyT0Fw+QTnW2JiC8IfFqCQuMHwEwDsZTtLuSAWwJKnlkpASALgOgKDdl2NyMJTEIRsX6PMR48oBCO2ulkNWPQOwJKfPdVB8AIgCEbBcG2oxrIFIBkmIGXEISKnCMyh5b4ZJJhoHMJEsYWxnngH80AJJJTlHNcea1mAj7xURfAZFjrihJldQagknrQg-B6KygcJJXXlH1e6+QSpmVC0jf66pga40gBDd6kAjgdU+gDXcINHqNBerDT0aEBiMlyDaHUDKi8rzomgNsaoSA9RjImdceMkAJzOpmHQcGKy3kfPhvs-IosKJqn+A4nZWRPiNSRAvFZAAhDQ+BUj8AoPbBxYtMDQw0Mu1d7MJDWDsKIMAeAQFCFgfAfAEgDWN2wtUHQkBeKZjwkISAPjX20EDlGAo8oxBiNmBmrRvIJB+MntEyAM98BpEeMSgcZCp4xMob+-9gGwkK0iTCChOD5WNkVckiyaTK2tH8CqnZ6rgFapvrmoGLrJSFvkP5bYZ4+l1vVNeaoaBtStqfBMe6nbfRmnKJWXcaYIYEilWc41EFEYDk1phbCqd8KVMgDoagkBMTCw0IalECDJqiwQBoMQCAn78BfrwUWC9b2XhAPutdG7Llbrfru+zh7j2sqvb0SIh4PU4Egcy8tCB0lHCrWR3BFHGQapouPHGfqJR6qtbpqMxrzxPQGeiWwjxwy8favx6Y0yrSLJdXOJZf45pkDQgICgJAABqw6tmoXQop3W+EXBsGfT4n0QsNY6YJPAxBohDPGdM8-V+1m73yDc+uzdKrt2vL3SutdR6bCeZHt5qIR4wgcmWoF4joXSO2HS-WzUt4etRkfHlyYBW3wNLoyDfe-avLct5T2FyDW5OgAU-IFOuF8KVA60IbCi6hIoD6yGfT8NNuYGMPsKYe2K0HayZKVV-BKOati7mr8AbY3JczaWnJCr42pdrbZjUNJqjJBpNl3LhIjRvmqB+apNI6TiZWUwLhvA0RqC0X9bzI6yxehFNWBLV14n4eJ5NR40FnQ8KsQSDnGx1C89QV5iYCArOqX6UxighxbbRzZRVOCGWbx3ina46+PzCAWyN89a8r13rm7oTRtjtmcAUHPaIFtNuXLG5Ow7j6EWLfzSxiIHo1vHm25N0MkZQe6Fh+O1KCg-whLe8j77u3Dam0tvI8Hl317DcZ+j7QYZTurCPUT+7sIge08cajydxwZ2y+W+ZRHuvReTsx+byy5lfRofxq0ScSvuvCEsAoPwCABufcwj93XjE2Wc25+d1bwvM-M9okbc27vxto63o0JzUANm1TTcc6yObLnFsHosB509hhR+QdlZXjXGJHB2GgFTn9tfUQd7n1xnjS-MBXpW9V80BZ8NRN8c8483FmVMg74D851j8lt2ZT9Iwwh5sQBXMkDr9Vtb8CZdgH9sFzx1smh3gCE1QGgN80A0Bq43w1x7su1Kwhcu1TF6QQYWD5Ud06VTAodfN5BYceF2xroJcUswgKACZjBWxBD4k+V8lIAEA54cBcB99RYCDIFE8KDqhulIxClGDqlbBdDvQ6CRcvFCdMAWIqIJhowGBW4GAABZRCHFdiDJHgo8fguIQnYQpUD3agtsQnGQzGKAeQ44JQ5IFQnDdQjEZIZIV8KNFg8ofQoGQw3Q8UEwsXWUTAKVQYR4XgHiGw2wp4FwmHIwdwtIonEQ7wljKQ3JXsAIuQhQkIsI5DNACIxwfAVdTtTcegy0RI5YS0EXFpUw+QNgDQGIZVDbXg7yOHfXUozw8ICo3w0o-w-sIIxQqUZQ1Q5o0ncgtEJAXY2PJ1Wsapbopg6wIGf0Po0ojIjiCiOFfOPqcYo8RmALDw26co5jBY+VJYwI+otY0IjYiI5IGcSAkkKkQ4i0Aw3ov0W4C4jgqbTBBFFABgeSN0fvXBHbAqF4psLw94qonAL4uo4I34xoqDQgrYzACgtARpTtSoOIkUHomAFg8UOgIGWEkAWwzIJXRdeE5oFCPvCYsICicWTEo1UQnEvwvJWolYho-4sk+QCgr8BpDo3Q8oaoQ470TokXQ41ktQXFQovgqY3E2Y0Unw3E-EqUokmU7XEACgwWWwc7EkDU6pdcek441ghklk66TAAAaQuGuCmGsL4gohuL1JAEPDSG4OFMlzENtVNIlOWJ+KiD+PCNlOtLRC8C8EE1pM8AhNJAuP9HYM9LhOyJ5IYA0QeMwG214F20jLeJNPFJqPjMJMTOJNlRTIoN9E3E7Vfx7WzPpMOJSKB0GLs3ZimXLIHyOENNeOxLrMWLjO+KbPWOTKtIoJqGoB-RJG7KTA6DuG9H7OKB-EuPkEdgonhxRImOGAnJrOnMqPrNkPNObMtPYwoPwBkmRLfBpPoOdKYKEEHLdNOKHPZKZEMAYEXRHJDIvJOCvLmLFNnIbPnNWIfKXKfLRGyyB07X3l-JExzO-H6ILPiRJl8CIF8B0F8BDIFI10nKxOgpnM+LnIJIQsXKaK82GG7jIMVB2OxFZWmR5mE2hKqRYroSIDIE+QhCq2SEhSxgdj6CQAKBuWSQkAYCuEMACgAB0EB7ZrkABqBgQdT5PgB2EbTBBgfAHiSShgISrgXwNS3iTsBgKQTsEgOwzsWrHxBgEgNQHxWw0i+AEEIYMgFgBoOQX8o4EsTlGC70GgaARPfgG8HUYlaZMkO4coRwFggSzAELfySABgN4B2XYd4BgWHJEBgCQCBfShgAAXlLIYBvJ2DeH4H8sCuWDpBCuMDCpNOirREpLQHXKgH0J7OoDXPMAWjoThC4CEE0lEF8vqoCqCuaomFaswBxI6q-EeDfKdWVN6p5iGu7kwFGugAmp8rqoatmujnmrapqvVNoA6sFmSDLIdJqADT7SjGGt2q4GoAOtqr8pmqatOtCsWvapTJiq8HwCEhJB5iA3iLem2pGq4GqA+qmuOp+r+DOv+sqI6t9CQA3g3PDADTHGhtepcHhqOu+tJDmr+qYwBqtJipqEcBoJBMnC3K-nxvkFGtsCJq+satJt+oWoprRsBrRBfKpG0OWFoEFnmUZ2ZpAFGqpHZums5qZxavOrtSppQrsBiKHFmS3O9kltGscFlsRq5uRvJqlEpvYxiu2DXEDydVfxx0lDSpZt4nGsmuJvlruEVtRoWMuo6p2ixC7LkiTDHDuHtqlt4n2udo5qCrdpRt5uVrNrRBMWoGBNuDBlTSpCBmDrhF4nevDrlsju5qVuHi9FxTYvkEOGODRAtuIi91zUdPBKuoL2TUgGqBwqOMrHD2bN4mtwPLQg2DzBOHkHwAJlCLuStLLpwA31oG2A3lrwdJbrrvD1zSwh7O6PbuUM7pmCDl7onNLuaGeETzHrRGoG2EeBoJnorAuPnobvixcDnrpNXtCPXsgG7s5z7o9SHvFn3txTTMQkjDPs8FvolHrozVzTtOXrbuvQ7utzuB7rv23u8jwFvRHvYwPqpEeHwFfD-tAYtXAeAcbpSq6JwcZjXq7s3tgf7ozXfqQdswPsqFSBr1zXwewaAbbw3LBLvogeIcBBgYJjgb8lgKobVAPraMqFjz-p3DAeYdzQXAPMvozUgZTW4dfoHsoc-vLseCQEcEgL-ukaYYXsbq8QIeYfka2EUd4YQcsFUfHu2BKUcin3iwMd0avtoJsAkfvtFkfufq3vIcHuhA-pTIPugCaUXz+CxxcccdwfsdoDYcAbccfugZfrMf4csfjscCtGrv0aidcaccKVSNkaIYfpIaay8bft8YEcwAPrtMqXSfsdyfYYidoNqa7QDA4YKYUYSe8ZUf8a-pKAnGqYaazJkm6GyeWEaeqGabkc4ZMfaZh3MbKdLq-qQCwk-yx1GfGZYZGazN9CMcmc8bIZKeHuSeSEZzfL-trupEIcXovvOe2daaftIZ4Y6dKeSe4xsD6adSuZ9AucbtsA+a2diagfuaUfgaSa6fLqBwtrec2p7L+eGZ9F+cIeMd2Yef2b8dHq-qnCALsdu3hckbwc2YRcmfieKb4NmeScrGSFPoYfxdxfi29mhYJduaRaBZ8YOdBfHtsG2BlEhcgDpYDq+dpeiZhYmduaJb2ZJZBbRfLojAVm5ZKXpZpf6foKFfyfccKdMcedZclfHoVloe5bOZidhf1YnBudVbaeJYoaebZZvGSFaL1Y2oYIVYdPtYSP+bNbFYtc1eQa-rQHwCpC0Zrudf5YZ2dd9FdbuaKfdZZdRa9bBfwE6DtfoNAb0fi31ZpCipadNabsBbgZfh0zmfEHRcWeCdOftbTeTeDaVYZczaZbgajfzYPtmVVO5aMNTSDcKQAeNbDd-PVafDeHxkxhgStYaVBmbY7bbZmEwpBirY8ezY1ejeoa-pKUtD1cnYdfLadfoM7Yzcfu7emfaj7f2GGHra-rjaEGWf0fta3fqZ0MrZNZ3dFeRf3f3EPcHa1ZQsrBOax1LfHdJEFenet13fNd5H7aPeSe2CPrLL-tHHlfXduFXeVeMaAx7Z3rzeSZoDQFT1zR2iSuudg+YNva7YfaBeA5fePfLrGceGntzWZL5cdanYI+3YBYjcfeBcQeSZTHwEpcbuNdo7w9Tf-d6Nnd7efYHbI-HpSqQF-q-cTZ-Z470IE-DeQ49fncEcXesYweo8Dbo67QAZdcY43uY6Bdzb3qtZlEb25e3Bkd6p-f1b0+FeraE+Uctbfe6SpFEeo6zLs-Wfw948c-RRiDHrE4ruSFsH9cbqtCyevYrGicGZ6CU+yIC91LQ+SFmW5Yi9xqGai88GidVMy-i5yMC+SaxGbu5dBMi+87K-mVDb84S8K6tdC8FllazJXthY-PmW-Di73f87q7fccG9i4pCcbra+qWbscDw+G5EzWcQ78+M6C40bXCa8-LWakazOdM6-Ndq6S6tap2-QTaq8y+89y-2-W-dc2+OCC7QBcHA7S4+dy7w4SOO5q4K627fbXDQEg9zTTvoLu9hccFXZ+8M7gbO6HytbXMeEw7wf++q6y9Se++h5VcfqQ669m7JeoGSCo7wftYB+84m5mGh-y8S-O+SbHCQC45TftbW9haXqTEp8B-IeB6C8qC9ik++dW5-bkis97JO5Y4Z+SexEcA08bo55p-Z+idp4R+tyR-NZR+2+2CpHoaF7F5-a1E59p4J565jfHqoNsHc7we3BF+0-EYN7Dal-dZl9e8u7C-iyN6dJ-dx656e8J5B7feoEeBXFK7Z+06+987p5DGe6J6tZcGSG3G5c3Nt8N5xe56Bd56HfwGgHOzEY+e3PG885+aj6B-9+d817REqCQDJEW+N9a+pfT-p8z6C-wBpPisG9pc9-G4+bV665j5c6pCbVlfr7t5+cL-s8R5m93qC+2FsG41lc7-D7w-3n19H8d414XfLrVo+4yaV+05-Nr6n5e+z83FvGbeIhw4d6y4wp36FfV6S-W0w3zA2JVSuBiC4gyQyrkEfyAA)**<br>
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

> [!CAUTION]
> **Turning in evidence:** Every LMS answer is text. Paste commands and their output as text, not as a picture of text, and copy capture rows out of the ENE sniffer as text. Screenshots are accepted only where a question asks for one, and never from a phone camera.

> [!IMPORTANT]
> **Lab Question 1 - Task 2 - Baseline**
>
> Paste the `wifi` and `ip route` output from step 5.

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

> [!IMPORTANT]
> **Lab Question 2 - Task 3 - The Survey**
>
> a. Paste your completed survey table from step 10, plus the raw `wifi scan` output from **P7**.
>
> b. List every point where the Laptop could **hear** the AP but could **not stay associated to it**, and give the RSSI threshold that separates those points from the ones that worked.

## Task 4 - Read the Coverage Map

Your eight points are samples. The heatmap is the whole picture.

12. Click the **Heatmap** badge in the toolbar. Coverage paints across the canvas: warm where signal is strong, cold where it is weak.

13. Click the **Both bands** badge to cycle to **2.4 GHz**, then to **5 GHz**, then back to **Both**. Compare the size of the two cells.

14. Look at where the coverage falls off and match it against the floor plan. Trace the straight line from GW-AP to the master bedroom and count the walls it crosses. Double-click each one to read its dB.

15. Take a **&#9776; -> Share -> Save PNG** screenshot with the heatmap on.

16. Turn the heatmap off again before you keep working - it is easier to drag devices without it.

> [!IMPORTANT]
> **Lab Question 3 - Task 4 - Walls, Not Distance**
>
> a. Upload your heatmap screenshot.
>
> b. GW-AP is about 50 feet from survey point **P7**. Create a table that lists every wall a straight line between the GW-AP and P7 crosses, with each one's material type and dB blocking, at the bottom of the table provide a row that totals the dB.

## Task 5 - Watch a Client Join

Coverage is only half of WiFi. The other half is what happens on the air when a client associates.

17. Put the Laptop back at **P1** (living room) and confirm `wifi` shows it associated.

18. **Right-click the small port circle on the Laptop** - its `e0` NIC, not the wire - and choose **Sniff e0**. A capture window opens titled `Sniff: Laptop.e0 (interface)`, with a dotted connector back to that port. Leave it running. A beacon frame arrives about once a second.

    Capture the **card**, not the wire. You are about to walk this client out of range, and the moment it drops below 2 bars ENE deletes the wireless link out from under you - a link capture would close with it, right before the part you came to see.

19. Now force a re-association. Drag the Laptop out to **P8** (master bath) and wait for the link to disappear from the canvas, then drag it back to **P1** and wait for it to rejoin. The capture window stays open the whole time. Watch it fill.

20. In the capture, find the join sequence: the **Probe Request / Probe Response**, the **Authentication** pair, the **Association Request / Response**, and then four **EAPOL Key** messages. Select those rows (**Ctrl+click** each, or **Ctrl+A** for everything) and **Ctrl+C** to copy them as text.

> [!IMPORTANT]
> **Lab Question 4 - Task 5 - Association**
>
> Paste the copied capture rows covering one complete join, with the header line.

## Task 6 - Pick a Drop and Install the Second AP

You now know which part of the house is unusable. Fix it.

21. Look at the three spare drops **D1**, **D2** and **D3** on the map. Before you install anything, predict which one will cover the dead area and write down why - in terms of distance and walls, not "it's closer."

22. Drag a **WiFi AP** out of the Templates palette on the left and drop it on your chosen drop marker. Rename it if you like (right-click -> Rename); this write-up calls it **AP2**.

23. Wire it in: click **AP2's `eth0` port** and drag to the SW1 port for the drop you picked - **D1** = port 3, **D2** = port 4, **D3** = port 5.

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

> [!IMPORTANT]
> **Lab Question 5 - Task 6 - Choosing the Drop**
>
> a. Name the drop you installed AP2 on. Paste the `wifi scan` output from P7 showing both BSSIDs.
>
> b. Screenshot the **SW1** **Ports** tab showing which port AP2 landed on.
>
> c. For **each** of the two drops you did *not* pick, explain specifically why it does not solve the problem, naming the distance or the walls involved.

## Task 7 - Fix the Channel Plan

You just added a second transmitter to a house that already had one. Both of them shipped on the same channel.

27. With the Laptop at **P1** (living room), run `wifi` and read the whole output carefully. Look for a **Co-channel interference** line, and compare the RSSI to what you recorded at P1 in Task 3.

28. Move the Laptop to **P2** (kitchen) and **P5** (office) and do the same. Record RSSI at all three points with both APs still on channel 6.

29. Double-click **AP2**, open the **SSIDs** tab, and change its channels:
    - **2.4 GHz channel:** pick one from the non-overlapping set `1 / 6 / 11` that GW-AP is not using
    - **5 GHz channel:** pick anything other than 36

    Press **Apply**.

30. Re-measure at **P1**, **P2** and **P5**. The co-channel line should be gone.

| Point | RSSI, both APs on ch 6 | RSSI, AP2 moved off ch 6 | Change |
|:---:|---|---|---|
| P1 | | | |
| P2 | | | |
| P5 | | | |

> [!IMPORTANT]
> **Lab Question 6 - Task 7 - Co-Channel Interference**
>
> a. Paste your completed table from step 30 and one `wifi` output that shows the co-channel line.
>
> b. Screenshot AP2's **SSIDs** tab showing the SSID, the password, both radios and both channel selections.
>
> c. Adding a second AP on the same channel made some measurements *worse* than having only one AP. Explain the mechanism.

## Task 8 - Re-Survey

31. Walk **P1** through **P8** one more time with AP2 installed and on a clean channel. Fill in the after column.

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

33. From the Laptop at **P7**, confirm the network actually works end to end:
    ```
    dhclient
    ip a
    ping -c 4 192.168.1.254
    ping -c 4 8.8.8.8
    dig example.com
    ```

> [!IMPORTANT]
> **Lab Question 7 - Task 8 - Before and After**
>
> a. Paste your completed before/after table.
>
> b. Screenshot the canvas with the **Heatmap** on, with both APs and their coverage in frame.
>
> c. Paste the `wifi` output from the Laptop at **P7** showing the association through AP2 with its RSSI, band and channel.
>
> d. Paste the `wifi scan` output from **P3** showing both BSSIDs advertising `Bobcat-Home`.
>
> e. Paste the `ip a`, `ping -c 4 8.8.8.8` and `dig example.com` output from the Laptop at **P7**.
>
> f. The second AP did **not** get a new subnet, a new DHCP scope or a new default gateway. Explain what the second AP does with a frame that arrives on its radio, and why that means the Laptop keeps working without re-addressing when it roams from one AP to the other.

<a id="part-1-evidence"></a>
## Part 1 - As-Built Evidence

Prove it ran. Paste terminal output and capture rows as text, not as a picture of text - your instructor has to be able to read the numbers.

> [!IMPORTANT]
> **Lab Question 8 - Part 1 - Project URL**
>
> In your finished Part 1 project use **&#9776; -> Share -> Generate URL/State**, click **URL**, then **Copy**, and paste the link into the LMS quiz. Paste it on a single line, because a URL broken across two lines will not load.

<a id="part-2"></a>

# Part 2 - Enterprise WiFi: Covering a Shop Floor

### ENE Start Point Open a project named **WiFi 2 - Enterprise Coverage**.<br>If you are asked, choose *Open in a new project*.<br>
**[WiFi - Part 2 project in ENE](https://www.its.ohio.edu/ene/#N4IgbiBcBMA0IDsCGBbAplEJ4BskCNMBJAFQGUBaaAZgAZaACAdQEsAxFhgBSQCcAXBtGwgA7gGcAcqgyQQrDkIYUGAUQT80vAA68W4tAwDCAezBakAcwzx+4zNFrQAbBVoAONwFYSNSAEYAFgD3ADovAE5AgC0RfhNtExwTSwBPKFAIGHgAYyQEMCR7SFBtfIyQAA8oaAB2QPh0yCoaAF94AC8TExQoWlDAwOgI9pAckwBXDS1i0BycFjQNKHd4A15zXhr4XknNLeyQADMWXjRRJBwcKH810RZ+HIALKGpc5ImAE22QLoRZRxrBC9ALwJDaV6jT5oMAsHJoYoAbVALG+cmhYAA+mh3GhAnFUtpZCBeEcTCJqgFHLRGlBnLUvPAniZxPxkOhMEZJEYKP5MQBZFhXETjBAnSwZKH6bR4VLSDlyLk8-wMQXC+CiKBeGkgF4BbXtFFokAYzH+dyfagEomYUnk+CU-weVYgJpO6CM3UstkyTncqiYgAySH4TxsYxMYpYEpKUvEMqQct9iv90AYwdD4c1AQZTK1tENIFRmFN1FqOWEtkJxLtFJugWoLrd0H8by9rPZxOctAoJEjmK4Z3E9lykfFkvgn2lsvlXZ7fYQ3CHI7ENw9eapXkLxfRMMxXmc+H81prZLrOdzrqgtXoTO9ncwTDQOGhW1HUZjwFG2e1G4NsCNEs9wZJBaBPW0zwdG5akbWlIAiWD2x9BUQCMCYzkxAB5cwEBFMdownE1p0TWdOXQwxsKWERs38dddTXLcAKLY1TSidwjnAuRSQAK3PfxalbODWzo5kO2TEAiAQT4JhyfgWH7AAJNAQy0TEACU2ExSQTH0cNRXHEoQG41AUBYBBPxASMoH4XgJjQeAyn4fZcLkHJTnmcMwyQKdzL6WxKi4ExRC0GpWjjBMkxQyTpNk+TFyUlTeAYDSGG03TqJqET823Fi93wMtw34atMHmSZvigyBnHcJsVhdUTkOJNhdg0RY3wjD8KmlIhjSOZq5K0ChNhYP4RBQJAckwLxoEgLxgnoSBqGoSBBkgWhj0nBE5OQOTIyRUAHzkTCnnkhgAFUEBYTZxAeVIGAAEUkMh1qLCE5GE0IaC8UJ3pgkR1lheEkRNBB7AAXULA6QCOk7zsumYbvux7KxezB3s+77qGgUJagiP6tABhEoERYGwYh8TLG6SwcDQUJxl6eAWFekAwhZ0J3DxjY4UJyBiaeJyIUnEG-vEF5waYyHPhB0IKZSamREZzBWcCAYOYJoG+f4AWSeF0WyZQ0qviOPAzlpnp5aZ-xvqt57-q59X+ZESWV2HXXxfEtBKlQGUabp83MAQ773GVltnFCah8TWfG7aJ3UHcF52RZAcGxZAPB8GfQLijGJZ9hAHKgKxT4XHKkAiptLi9hCiqYM9JoXB1erIbU579IIwyzP2I5xu50A0FDMDDOhcQcj0bQdpc+QAEFJAYAAKJrI363gAEo-v4EM4U6pn6gGfoaCx81RqKABrBwvC+j0L-P0IwNGbzTIQU7Xpsuz4DGia5Cmma5toBalpWpwed4B9yeMeQeCIR6M3HorJw30ACKDAX4IGPogkwDAyBMGevfMyT9rK2XsuAPACB1AEGpmiF+BCUAmGhJgJBp94DbThlACIEQ37jUmtNWaq1f6LWWnNK0owQGWydBUMoZxlhyCESIMARCSBWBuDqIekCx5xUwJhNgbAiBGFUGvDeH8UQW1qFjRw3096zSPuIU+chL4fWvjY2+YJPgP1wZAChbCP4gC-lw+aqhnCQAAELuEgKodmgjQyW0cKIvgOdMBSPgDI-IciYyAhNBA0e0C5AAHFTqqDICQXRcl9EozekYj6e8zERxAGNSxZ8r51JvkAkA2DH7P3we4jh39uHLSCUYfxMB8RhNAaEFhUTxH8FieE6Rsj5HwVYak4e6TVFyH5Jk-kJA56MPMKvNY69Clb1RqUkxLDbGVOqVYkANjLnXwcU0pxODWmvyqewz+nCf6QFqKod5S1aC1DzqMVkei1KVz2sxW0-gKDQg4htVkZkN5WTkP0RFN8AD0YEGEe34ApBImAd6BD3pjb6edQYMJDBUJYpC0DkLaSSCY1MQU7hJOC7aIidi0rQJICYKB04HCdPAPY+BJhSUkp3buEynhopAOISYvB4SSD7qIEwvBzn8WMf0J0KLoCVJsvkcQeAMlPPEAARzsrwbyGB85cSZSGSJrLqYcq5SFGAOp+WCs+MKrQXd4RiolVK9Csr5WKuVYc8pGqtWmpBnqpZBrjUWBoRaxlFBtojNteyzl3LXjOomPwAVUw3XTFJKKyR-c-rSv9fwBVSqDmquGREUNcRw26rhRPapMbTVxpTp8J4ORtBkHxo63uyB8BkLwY8xISR6WeuJEI0xIhyVDspSOgh4gJj4H+OMkp1b1W0GRZqx2aAu60v4JklSFwmggBVWU0xJzHYg17RsR156CXox+laeOd7NjCDek+6gX0fq41wMpAwd10JNt7R-aA1Vbwmh6EgMypE5DjXQKEZIeRrgOW6DgMg68BBVsveqp0Eqx04HUMaC9Jj8MjO3JOsVESJVzuHa46ly7V191wyYkx27d0bQPTgI9J7ExsZDR6SpTt30PrRj+jGWNfpvr7bwT9j7jGSb-SIamRQ0DAdNePMDrxuyKJg3B8mdlWShEQzTFDlwRBEaw3wdd57g2Xu1FZjDJHBOXo9LfcGd9PiFAQPCKljy04ZxZCVHOVciyijIKh2Q-RAjxtNEcfwXgJpVnLpK+4jwXjVxSU0RsDd7ziQwS3fCFlEgCGKJq9DAhTAdUMmA0AVCaFyDoSITZsgWFgiuEFBdCH1TzOUfqkgalTqSAANKoOSiqKRoxP0NeocSFrJK5LmGYXMy4yRgrGnW3uhZUCo1DZG+N+IDBJ5cAoIGTC-j-EAE1GlWkMo1hbtlkGtY3it2ZnWNs9aaX1pRiz4UgAO2Nibp2KDqLYMeUY+JDIJJcry-r-2J5kDUgANQoJowMOjRheAqLDhR0KBtRq4DySeORZKNOcLjoh+OEd7YB8TigZBjoQlGL88Bu2VEA-jNE5QDARYJAYJ8XY2gTuNPZuzwnXOxGGBUPzkXQuBf+MabjCXiPMDc7OLzuXgvhfGEaSI1XdOJ4a5l3z5k8vdd3T+aMILOBM6hfzfLSL0W+jhHi3uFsgRCCpeJOIDLzxzyBHcLXLU0A4BIUhqDi7V3bvvgMqAY+ZkttazK3YGoOpU81fjyAEBA85tNdLs9+hiA3vtbW11zbmBtsE7V81ovE2isMG0MIMKaxrqfBBZHow-JVAUCMJhNSXArM1LkKT9ApgdAAEJHAuCmeUAIBY3YoUnt33v2Tcn5IciPsQz46ZoGgGZufLlHCtGJSAfAw4GVOH6QtWokBJ7+AWmweCWqArdYOG2dO41dokPnQFghzw+Q-w1woI5++QnwOOhk9GPWFCretyvm-mi6uABAwWWc8IjuVW-AmcDwcUswOexahklIeKcEOo7eC22KcBcIkYUWlwMWbuTEDKpoeK1ASAnE6WDwAeFUXg8ObotAP6d4Yky+Z24OxWtWCeSeVeKeiqaeTqmBWebcvcBB+eT2UwxebWq2n23WW2v2aSRutC9ex2je2gAi-y7ene4kK+PefeA+Q+W+5yY+aAE+2g0+TglO8S1OC+p+8AF+7emA1+UQ8Ed0y000EQfSEQvy-kgUwUH+3hykoo4gv+DGbiYBUkkBA6FK-+uQTwQBz4UAgwcB3kCBMB1Ktu9urkYWbUqe2B48eBueFQlI-BV4q0awqI5BLOowVBCANBcsq09BgEu4WIXgRwwwbB-04WlI7gEQIeC08OjchWqO6ORAmOeEYhTyHiXibyvCK0LKVS82JYXaWstsgMFQGsDyBCTsUAXcOABgbeeosBo4yQBwIAlgZwVEowVRLIOBu0ZKeeVQrwtwTR7gpBrRmAAqTkZscBpRIWzW2KDMzutBruzg7uWItQaAh8PuJUCwMSFUYe4eTQRi+WghxIDOpO5OceChaxHS3iPCfik8fSdJo0ex6IBxeEjxoJOAdkjSnR3RdBDIyJmIEQnwPybB8wiwywFUzgPBNwdAdUBWKEDOTOCs5JFk78VJbybAd+-iS0bAEqj2+x3arJiq7JnJHR8JPR-QfJDBuUWI+A+ARwbhpcxUrkWJ4pfxC03YcEtQN4AhDUmAwYY8sJ7U2eqpLynS80zgwQ9I8EbAjJBenaBp8Ax8CAQUCAcq5agaIKl+xolhve-eg+w+9hOQ4+iqzhM+lOXhEYbJcgqQz4G2XJZpdBSJVpBcmInwSAaAOOGJzpYp4yOJRicEU0hJvpWSxm-AFAXAzI-wKxwZzyniryXS-gfiqg3yDpepzJCZIASZKZaZFax8mZvho+q+FA6+eSBZmAwUOAe+B+RZ5qZ+4wVZlk4a1g9Z1BLuvRlp-RqSWIRwgpWqTpYwLpvZbprYUpkAkxnocxKEci86Y5TOgZrcKps5GxXSISYFfitQMZb8TJJoLJiZyZogqZAaSq+5DKOZjOCkmEthIA2g2+cF2gbAyQiqLhs+FZ95Rpcg2g6E3sL5XRb5-QTZn5powwOQr6jpaWop2JwFVU0xXg3pEe4kCk-IRAbgohM56x8580k8EQ7yfijYsZxI8ZWsW5BFO5GZRMoAWZmAZFJAmEmEgYZAZ5cgfYSQaZzF5Zd5SQ7FJIC6ppr5CJ75jEgle4Qe+AyMZcxIElrpjo9cQkQQEFcpxINldlfe3IyMCFFQIZc5YZv8EQS5k8lUmFuxcZuFm5+FhF6ZxF5lkqB5IA1ltl9ljlgOGGrlZZRKDxXlZw3wvlvF-lFpgVoKAxmI9ISAz04VmJPZfEEG0xrYgQ8VRJmANBCA-wvAFAd0JgOQxe6VD2SFGlv8DIwSv8we+l+pRlZVpllVPMFlNVZFZAFFVFNF5ydFDF3QvAblbVlZXlnFOgcs3VPJrufJZ+CwyC9KxoOAFAFwuEYIFQGIXM3ULZ+UqJzmOGkiNyhA4CBMcNg1RczgJcqe3qfyzZcgYNi2TS0NMIsN1prZxcSNdm023hZNGNlNiWyWNNqMjS9wnwoYdI7VTxQ640p88aYN4IyQtp6QUN6NFNLZnu3u1F0h+NowaNoAMN8ImNX5mIzNKWstyNFyBNn5QtiQRwiWIgrBEtKtlNzBrBmB8t9NptaAqtCWSWmteNcgJhhNqcFA4gGwxtDNktg1QxIxVtKNjSitX5vtatGtrNcgAygtFA2geQZOQFJtSt5NZtLZqJ6JWttNqNPtqdg1EdgdniutA17tcdIsSppNtt9te4gpwpBdaA2dldTNjtkdIA5ZMd9wJwFAeAAZWsSdodudattp9pLd9dwdOddt5tfBltmdbNd8w461FQllh5VheZ912+DhThb18SWgLAJwxRdkreet4Nu9LAFAlgo53tjdLZbZHZI9DdydjNUtQQMtzt56jSRQUqRSS9tVR5J5m+1F2+F5V5h+29ege9mRKRxoOOYUZ+fw3MyIxdHQmI0AaA+6fEv4TRHmGorwWUy0UGtufpJgothpTxNZFeqmKBdu0JpcCQXd+6QFtumEhtBg66CAtKOAuA61x8+9aA8aSDgQnwNCFUgQl4dcGD2YWD9EMAdEBDioY4WgSwXqPNxp4YUJWc8Q2gdDRwDDlDTDRwLDUAbDVwnDG1PDfDQ1ZOJcRBojeRl4EjGDeo-EnosjIAakaA8InOkNH1pDtZQUFD6cVD6jtD1M2j-jz4ejBjkARjHDqcXDZjbtSD7gtpmtlIRi0xkj9jDcmUzjlDxAd0bADAyK6CcmyU3Q9M3jmALxAmyBATZRNDmjeglgfMYTOAETrGUT7DJj3D-+5jSAfTMtqTdETQIjnomTG4kjLj-iZwSAKCQKZsyjcgiq+Qz5NTqBtCwT9DLTbTrDnTsTpjPTCTmIOQLC09joGDTQzg4jWol4eoIzqzIBUMRIi4ejXMJDKjLTdTGjWjOjAT2zhjuzKG3Ti65jOIkx54aTnpdEYzUjeKOoLjg4l0KkDALzxxCz1FXFcs9znzGzoT9zfzHTxjezQLjGB9hz5otQ7MFUSWOobotEozKwuDBG9znIiqegnwRpaLLxqDXjaj6zmjITPz4TzD7T0TXT8Tn5SDZY9I6DNLa4UL2T4zMjuTcgbjrIuwPQK4bFTxmglmWL1DXzArWzwrOzhLgL4riD+4lzDpDRNjVI8rTqWT0jOTATC18QpqKzFTcgVTYtqclD2L-LmzeLxr-zprcTBzErmIDIs154sl01Ye9LeDjr8bzLcgip2g2gZklgyLhtrznLrxPLfr+rOLgrrTwbBLMTZr4bFrUQ4c544R6TVzAQdAjrtE+DyrIAdFDAz1HLnrzxpqPrvLMJDT0YzTQb+jIrALYbwLhz+UNAfEPyDbOo0LeoEz7bzlOAxgegMtWrmAX13FerQTAbuLvrvzZborRL5rDKSDRctEfEEQUGuWUG2YzbG4L7J7uRcgPAHcDA-i3QXNaLGbL2B7fL3zRr47JrFbU7JLvDhziWa0541IsrC+jbdQEFGacL7bpgKAugCIUqSURTwGrIbzHFGLqjhbh7oHY7kT57lbwLZ+mglQMhCDDK-AmI7gzg9754P6SHYeAJDHdmRA+ThTqoQnKgzcsA6CmCDA4BiCYYDAHs+gW0WbJgOb8IJ2XA4gDACw5gDAYYJsAAOl0VJ6npp7ULyIwDzibjrgkJp89hNpmGbgLhcFcKECIGSBoGQMNLIIJD9tGBPIa9g3-NQPGqx0gLJVCsBWtG2E0F4Ox7YBigtXdV2xdgPrzsmQwPcGcHSpp+MJsFYIYDkOhGMjgKkKEMwKcJStZzRQwNM88LJ4YMFKyI5yLs5zgK5-AO5-wJ5x0N57UJ1n55gAF6uAtFNCF0c4EM4OGGc0h9SzqPxwtdFpAAwJGIYCcP8AwC8aiHzsajzgALxKDHudfdfedtiXADdE2bNjdoA-pWM1BAlwR4qejzdyCIhPSgxueLzHfSn9eWD+eXdu2sczUpNahVRwTUDmjxeMeYCvfQDvcdefdeffe+e-eDf-efmseYzUADOvARB4krDnyQ92avfUBw-HAI89dI9nco8XehNjfcEH7njB5zJNDhFzLPcgCveBCk9HeI9Ns-d-e08A+RtrT-pun1B49Ui4+E-Q9kBeDc-k8nf8+o+C-o9sdHAeB8SLk1R-xzcJcvdkDODy8ee88+dU8C-jJjfeRHARGReg9NEwS69Q-6+1BG9dcm+ncLDU+pxo-F2sdk5oDWs3ARkS+PfS-6-uCu9fd8-I-m9AKq9oD4AQF8SSna+QZh8c9kARCR-u9K808W9C-+D4A5CVKOj+AQ9NGti0BPd68Z9OjZ8U-R9m-K-5+q8sH5QIe0B2-4kE+lw1+vdl-1+K8x-N9x++-7gRBIDIyUiOBS8V9JbV9O+1+w8ffG8N+m+e+x8Vmtcg3nnrbIO0Dq+X2gDTdwQeYK31E3DVSn--jn6At3Ro20RsL7AsCWauSRgjx9zmpu2teYjUBHCfARc+6joK-pgxv4h0iCiEMRovlv5cN7+PwMaM-1f7PE8Aw4Ufgyh-5eB3G4YIAXkUgE1AwBF-GaEM3wHQCh0sAh-uHgQE70kBooD-poDQHGgf+tQT4InyP5ukpoi7c-oQTpC2sz+3hO-mjUoGJQX+DzKmB-QYG78rgApeOmwMpD0hOBNtY-tKXOYkCFaAgtcE-2oEPNaBZwegfGh-62kIgMtHAU2xUEwACB3AgIHc1AGkD1BhwKgXoCQFiDUB+gvfm2XcDT0TBQQXgRYKUEBA9M1-WweQI0FPJEB2g9-roK-6fkf+P5HGLIKD4PtVBig4ChCxsFqDgh9g4QU4JQH2BXBUg4YFVHiE5hiB5g0gYQLDw+CghG1OAVSE0GODwhfmSIRILkA-8g8slIodS0CFcC-BnQpos23SHVCKBdQkQSVAiGf9mhYgPfvSAm4dCzB-Q5ISfyaKzUqhx8GoUILCGVMchEwn-uxx-SzCkOyw7ocBTMEMgVhNQx-qEK0GjDGh4wvITgExBhcuMFdHoScN8HHCZuVfM4YIOGHZDxBdw8bq2H2FCRPhRwxYW6EOH8CMhFwhwSMLf43C9B3-Pftd0ATi0XhM3CEefkIEBCK+GIsgYMJCEwiaBYwhEdEL360QjaqIt0tiPBFvDUmZguKl8PgFZDRBWw-4eD1HqUi6R6I2kcoO5GMjahlw+odcLoFRDi6GA2gDkEAGEDWw9I3EdKOpH1gwBdgl0ISIeb4A9AG1bYVMKODpwOhCoqwTyOKHTVcRdg6EcyOFFND-huIbyB0NSE0iyhlg-wPWyEgmiMhKo80XIHVFwgBaiIqQd5AiCa0vBzonEYaIqHGilRUI9YVcLhEiitRUgsnEkyKFhiuhCwzKLa2cAegBhqwoYYKNhHtRYx-whPrUE8HlDUOcEDMYxExGWDkxgJCMfiLAo-C1RGon0aSKkGF8OOSYssbWIdF+Cax9orMecKjFCiYxlo30fcJYKxcihwYqAaCOYS2svSlYvEdmIJEej8xo41sfcMiAiMpx84y0lWL8HTiGWi4uwQ0FzFICFU1COMfcIpbUAHSJgw8WBUzGpj4ItrSvvyLNEbCRxtwscQKTSY7jpq8w-cW6QfFBAnxMA+se6M-Hn5mxV4zEPgElKVJ7xr4oYIuMIEgTXR9Yj8dGLXHfiNxrZbUKJRMHWCZxz44iVqBv6qiSwvAVIK11glHA-+yMIiemLAngDbG0xS5tAMonohqJtE-4TQDRJFCyJy0PcaxPeQlCRmowLiSaB4nbZ-hQwIUkULtFJCgJgzaYtx0kmrihcNE2ST+MlJ2lFJJQ9Sc+KUkLRqoA4tGqeKkkXiuqP4oEu2QMlqSzJxk8SXuKklaTeJP4iID+RLgmCTJEk5ydMTSYaSoJ7knSXhPTjuBAxhAvySJLQm2t-JZ4h5qFOFD-DBGtQYwdKLMEcTZxibcsRRM0kySUpP4o4DkGcAljLBQk7Kc+NjZ5TOJBU7SUVLwnQAcgkQIoRxNqk5STJVUxKVRIanXA5J+AIPA5MhaoTLBD4oKY2N6keS8JZUssMNPt4sTopJQsvmBLcmFT+ptk3HneKWnTF3Ai0sabaz2mVi1pfU2CUgHcBJZ5pLPfaQeNta49jp9U6aWKL345AbwiEnacCJunATXxTgB6SFPWmwSOy9EoEXPy+kNFlpdLYKdhOSkbS8JSWffIJMSEBBIZz49qaDL+nQyAZbIgRlgg+noycpQJGbijJ6ncTTp-wrwNQByASoTBhM2KmDJWB4DkZLEk8ZNJaHdAbJeEoxEgClGWD3AjMlaaNNunTViZJ0p6egL34RAnR2AzKTN3jY5SuxzYVaY9LCnPSpB+ADwD5PKGvi5Zz48HhL1ojMyMhlk1cdZNgmSjywRQvWUJB1kqS8i9Im2aLJVniypBqDQ8IJPtn0zuk2vA2ceKNmsyxA7M2Cf4A7LlS-BQeb2TbNEnyDrZSs-6WTJ-HUBPggQUXr5OWmRy4pcbWOZjPjl4TkselTka8G1meyyw4YuqXHLFmMC9+6UuoEUJqkV905lguuf2P9kwzYJE-Rch0IXYpjbZC+W1tqHfFDi8xOg3CarPuH4B72nZZ4ZFz7n0AcpwkGSrPMhGYTB5RI+EaKOdn3DPgtQI4O9MdGYwFBPc+eWDxEmmiV5DQgscVMm6ETpR+84+YLOAq3ylhhs+scbKgmmy+JONRiTfPEmeyj5TRfueZJXFQTh5JI0eZiFmo5BcZjo+9kh0AmiSnRSMlCYAsqgYcXWcgBKGAFuhYZUGsMsBRGXVkdCYFD3X+UQqWEnyMhGDFxtgufD3QXqsEvmV5MIWILYp0CpGXpmQUel32DzDBVgs0C5F-hk-XEEwtgWLye5YeJGXArsGcKXGPC9BHwtwUbyjm-ETWdWOpBg9RFok8RUh3YVLzlxKClNiAFkXUKFFlcl2Z3yimsLtFGi0sWwo0VSLUFH7QxcpEwVyKcFQcqvhlOrH0APhoY7xbFTrF6KsJw4nCaAsUXQAd5oct0oh38U9iolfi+uXYr9kkyA5l4uSddxTnlD4lzYaxV4qRkyiB5-skBevNMX3DP5lLKedPyyUKJQxCs6pQUuSVFL6FkCm3iYOiUV8jJYi2paYPqVSTGlAi9WdtMdH9yByho2bjEuQVBKh5xI4pZIPuHHMjgk8rwcMrn6jLg8RMgJYOMKXTL3qhRfIIgWg4OQngqQa6Khj+rQcwoQAA)**<br>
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
- **D.** Unless stated otherwise use the following DNS name servers: `132.235.132.73`, `132.235.132.79`

> [!NOTE]
> **Usable** means every address in the network except the network address (all host bits 0) and the broadcast address (all host bits 1). ENE will not put either one on an interface or at either end of a DHCP pool. Two prefix lengths have neither, and ENE accepts every address in them with a warning: a **/31** holds two usable addresses for a point-to-point link between exactly two devices (RFC 3021), and a **/32** is a single-address host route (RFC 4632) with no neighbors on its link.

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

> [!IMPORTANT]
> **Lab Question 9 - Part 2 Pre-Lab - IP Grid**
>
> Bring your completed IP grid from step 34 to the lab session and show it to the instructor, including the RandoNet /23 you generated, both network numbers with masks, both DHCP pool boundaries, and both gateway addresses.

> [!IMPORTANT]
> **Lab Question 10 - Part 2 Pre-Lab - Radio Plan**
>
> Bring your completed AP table from step 36 to the lab session and show it to the instructor.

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

> [!IMPORTANT]
> **Lab Question 11 - Task 9 - Baseline**
>
> a. Paste your completed table from step 39.
>
> b. Upload the "before" heatmap. This is the one screenshot in this lab you cannot go back for, because the moment you light up the first shop AP it is gone forever.
>
> c. **S7** sits only about ten feet inside the shop, just past the personnel door, and the nearest office AP is roughly 45 feet away, which is the edge of a normal-power cell in clear air. Explain why the reading there is not a marginal 2 bars but nothing at all, and name the single building element most responsible.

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

44. Open the **Services** tab, expand **DHCPv4 server**, and add **two** pools, one per new subinterface. Each pool needs the interface, the subnet, the default gateway, the pool start and stop from your grid, and both DNS servers (`132.235.132.73`, `132.235.132.79`).

    Press **Apply**, then expand **Diagnostics** and run:
    ```
    show ip route
    ```

> [!IMPORTANT]
> **Lab Question 12 - Task 10 - Router on a Stick**
>
> a. Paste the `show ip route` output from R1.
>
> b. Screenshot R1's **Interfaces** tab with `eth1` and all five subinterfaces expanded far enough to show each VLAN tag and address.

## Task 11 - Trunk the Shop Switch Ports

45. Double-click **SW1** and open the **Ports** tab. Ports 7 through 10 are the spare drops to the shop wall, and they are currently plain access ports in VLAN 1. Change every port you intend to plug a shop AP into:

| Port | Mode | VLAN | Allowed | Native | Description |
|:---:|:---:|:---:|:---:|:---:|---|
| 7 | trunk | - | `all` | `99` | TRUNK to shop AP |
| 8 | trunk | - | `all` | `99` | TRUNK to shop AP |
| 9 | trunk | - | `all` | `99` | TRUNK to shop AP |
| 10 | trunk | - | `all` | `99` | TRUNK to shop AP |

Press **Apply**.

> [!IMPORTANT]
> **Lab Question 13 - Task 11 - Trunk the Shop Switch Ports**
>
> Screenshot the SW1 **Ports** tab showing every port with its Mode, VLAN, Allowed and Native values.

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

> [!IMPORTANT]
> **Lab Question 14 - Task 12 - Place and Configure the Shop APs**
>
> Screenshot one shop AP's **SSIDs** tab showing both SSIDs with their VLANs, both radios, both channels, and the trunked `eth0` uplink.

## Task 13 - Verify and Tune the Channel Plan

52. Turn on the **Heatmap** and look at the shop. Cycle the **Both bands** badge through 2.4 GHz and 5 GHz.

53. Walk the Laptop to **S7**, **S9** and **S11** and run `wifi` at each. Look specifically for the **Co-channel interference** line.

54. If you see co-channel interference anywhere, fix it: change one of the offending APs to a different channel from `1 / 6 / 11` (and a different 5 GHz channel), **Apply**, and re-measure the same points.

55. If a survey point still will not reach 2 bars after the channels are clean, decide *why* before you reach for the power slider:
    - **Behind a wall or the racking?** Moving the AP will do more than raising its power.
    - **Inside the induction heater's noise radius?** Power will not help at all - the noise floor came up, the signal did not go down. Move an AP closer to that area, on the near side of the heater.
    - **Genuinely just far away in clear air?** *Now* raising transmit power is the right answer.

> [!IMPORTANT]
> **Lab Question 15 - Task 13 - Channel and Power**
>
> Paste one `wifi` output that showed co-channel interference and the same point after you fixed it. State your final channel assignment for every AP in the building, office APs included, and confirm that no two APs within range of each other share a 2.4 GHz channel.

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

> [!IMPORTANT]
> **Lab Question 16 - Task 14 - Two Networks, One Radio**
>
> Paste the `wifi` and `ip a` output from all four shop endpoints and your completed table from step 58.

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

> [!IMPORTANT]
> **Lab Question 17 - Task 15 - Broadcast Domains**
>
> a. Paste the `traceroute` from Tablet-Shop to HMI-01 and the `ip neigh` output from step 60, plus the `ping -c 4 8.8.8.8` from Tablet-Shop in step 59.
>
> b. Tablet-Shop and HMI-01 might be twenty feet apart and associated to the same AP. What does the hop count prove about where their traffic is forwarded?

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

> [!IMPORTANT]
> **Lab Question 18 - Task 16 - Final Survey**
>
> a. Upload the "after" heatmap.
>
> b. Paste your completed before/after survey table.

<a id="part-2-evidence"></a>
## Part 2 - As-Built Evidence

> [!IMPORTANT]
> **Lab Question 19 - Part 2 - As-Built IP Grid**
>
> a. Finalize the IP grid you drafted in the pre-lab using the values actually running at the end of the lab. Give R1 one row per adapter (`eth0`, `eth1`, `eth1.10`, `eth1.20`, `eth1.30`, `eth1.40`, `eth1.99`), and carry the VLAN ID on every row. Add a row for each of the four shop endpoints with the address it was leased. Paste it into the LMS quiz.
>
> b. Name one value that changed from your pre-lab plan, and why.

> [!IMPORTANT]
> **Lab Question 20 - Part 2 - Project URL**
>
> In your finished Part 2 project use **&#9776; -> Share -> Generate URL/State**, click **URL**, then **Copy**, and paste the link into the LMS quiz. It must open the working configuration carrying your own addressing. Paste it on a single line, because a URL broken across two lines will not load.
