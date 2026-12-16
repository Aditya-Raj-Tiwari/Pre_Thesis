# Blind labelling sheet (to be labelled by the student, not by a model)

For each answer decide: is every step of the derivation valid for this problem? Write your labels in labels.csv (columns: hid, verdict valid|flawed, first_wrong_step, error_code, minutes_spent, note). Do not look at results/ or judges/ before you finish.

Error codes: E1 wrong theorem, E2 missing/violated hypothesis, E3 invalid min-plus/calculation step, E4 burst propagation, E5 residual-service misuse, E7 toy-case generalisation, E9 unsound value, E10 valid but loose, E12 theorem not in list.

## H01

## Problem
Three flows share one FIFO server offering the rate-latency service curve (R = 20 Mbit/s, T = 0.4 ms) to their aggregate as a STRICT service curve. Their token-bucket arrival curves are flow 1: (b = 2 kbit, r = 8 Mbit/s), flow 2: (b = 6, r = 3), flow 3: (b = 12, r = 8).
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest worst-case delay bound (ms) for flow 1 that you can derive with the listed theorems.

## Submitted derivation
Step 1: [DEFINITION] The FIFO server offers RL(20,0.4) to all three flows together. | result: rate-latency (R = 20, T = 0.4)
Step 2: [TH_TB_SUM] Summing their bursts gives 2+6+12 = 20; summing rates gives 8+3+8 = 19. | result: token bucket (b = 20, r = 19)
Step 3: [TH_FIFO_AGG] Flow 1 delay is bounded by 0.4+20/20 = 1.4 ms. | hypotheses: fifo (The given common server is FIFO.), stability (19 <= 20), positive_rate (20 > 0) | result: 1.4 ms
Final answer: {"verdict": "bound", "value": 1.4}

## H02

## Problem
A flow of interest with token-bucket arrival curve (b = 10 kbit, r = 5 Mbit/s) crosses two servers in sequence. Server i offers a STRICT rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 50 Mbit/s, T = 0.5 ms; server 2: R = 80 Mbit/s, T = 0.8 ms). The scheduling policy is unknown. At server 1 a cross flow with token bucket (b = 2 kbit, r = 5 Mbit/s) joins and leaves after server 1; at server 2 another cross flow (b = 5 kbit, r = 8 Mbit/s) joins and leaves after server 2.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems, give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [TH_BLIND] Result follows from the stated data and theorem hypotheses. | result: 1.919444 ms
Final answer: {"verdict": "bound", "value": 1.919444}

## H03

## Problem
A flow of interest (token bucket b = 4 kbit, r = 8 Mbit/s) and one cross flow (token bucket b = 2 kbit, r = 6 Mbit/s at the network entry) both cross the same two servers in sequence. Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = 80 Mbit/s, T = 0.6 ms; server 2: R = 20 Mbit/s, T = 0.6 ms). The scheduling policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation

Final answer: {"verdict": "bound", "value": 2.270913}

## H04

## Problem
Three flows share one FIFO server offering the rate-latency service curve (R = 20 Mbit/s, T = 0.4 ms) to their aggregate as a STRICT service curve. Their token-bucket arrival curves are flow 1: (b = 2 kbit, r = 8 Mbit/s), flow 2: (b = 6, r = 3), flow 3: (b = 12, r = 8).
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest worst-case delay bound (ms) for flow 1 that you can derive with the listed theorems.

## Submitted derivation

Final answer: {"verdict": "bound", "value": 1.4}

## H05

## Problem
A flow of interest with token-bucket arrival curve (b = 6 kbit, r = 3 Mbit/s) crosses two servers in sequence. Server i offers a STRICT rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 50 Mbit/s, T = 0.2 ms; server 2: R = 100 Mbit/s, T = 0.6 ms). The scheduling policy is unknown. At server 1 a cross flow with token bucket (b = 20 kbit, r = 3 Mbit/s) joins and leaves after server 1; at server 2 another cross flow (b = 2 kbit, r = 8 Mbit/s) joins and leaves after server 2.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems, give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [TH_BLIND] Result follows from the stated data and theorem hypotheses. | result: 1.504875 ms
Final answer: {"verdict": "bound", "value": 1.504875}

## H06

## Problem
A flow with token-bucket arrival curve (b = 8 kbit, r = 2 Mbit/s) crosses 3 servers in sequence, each offering a rate-latency service curve (server 1: R = 50 Mbit/s, T = 0.3 ms; server 2: R = 40 Mbit/s, T = 0.3 ms; server 3: R = 50 Mbit/s, T = 0.6 ms). All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest end-to-end worst-case delay bound (ms) you can derive.

## Submitted derivation
Step 1: [TH_CONCAT] Concatenation gives R=40,T=1.2. | hypotheses: causal (all servers) | result: rate-latency (R = 40, T = 1.2)
Step 2: [TH_DELAY] Delay=1.2+8/40=1.4 ms. | hypotheses: positive_rate (40>2) | result: 1.4 ms
Final answer: {"verdict": "bound", "value": 1.46}

## H07

## Problem
A flow of interest with token-bucket arrival curve (b = 3 kbit, r = 4 Mbit/s) crosses two servers in sequence. Server i offers a STRICT rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 80 Mbit/s, T = 0.8 ms; server 2: R = 80 Mbit/s, T = 0.4 ms). The scheduling policy is unknown. At server 1 a cross flow with token bucket (b = 10 kbit, r = 5 Mbit/s) joins and leaves after server 1; at server 2 another cross flow (b = 6 kbit, r = 8 Mbit/s) joins and leaves after server 2.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems, give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [DEFINITION] TB(3,4); strict RL(80,0.8), RL(80,0.4); local cross buckets TB(10,5), TB(6,8).
Step 2: [TH_BLIND] Hop 1 residual latency (80*0.8+10)/75=74/75 | hypotheses: strict (The aggregate service is strict at this hop.), positive_rate (80-5=75 > 0) | result: rate-latency (R = 75, T = 0.986666666667)
Step 3: [TH_BLIND] Hop 2 residual latency (80*0.4+6)/72=38/72 | hypotheses: strict (The aggregate service is strict at this hop.), positive_rate (80-8=72 > 0) | result: rate-latency (R = 72, T = 0.527777777778)
Step 4: [TH_CONCAT] Minimum residual rate and sum of residual latencies. | result: rate-latency (R = 72, T = 1.51444444444)
Step 5: [TH_DELAY] End-to-end D <= 74/75+38/72+3/72 ms. | hypotheses: stability (4 <= 72), positive_rate (The stated service rate is positive.) | result: 1.55611111111 ms
Final answer: {"verdict": "bound", "value": 1.55611111111}

## H08

## Problem
A flow of interest (token bucket b = 6 kbit, r = 5 Mbit/s) and one cross flow (token bucket b = 15 kbit, r = 6 Mbit/s at the network entry) both cross the same two servers in sequence. Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = 50 Mbit/s, T = 0.8 ms; server 2: R = 50 Mbit/s, T = 0.4 ms). The scheduling policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [DEFINITION] Entry buckets are TB(6,5) for the through flow and TB(15,6) for the cross flow. | result: token bucket (b = 6, r = 5)
Step 2: [TH_BLIND] Treat the through flow as interference: the cross residual has rate 50-5=45 and latency (40+6)/45. | hypotheses: strict (Given strict aggregate service at hop 1.), positive_rate (50-5=45 > 0) | result: rate-latency (R = 45, T = 1.022222222222)
Step 3: [TH_OUTPUT] At the next hop the cross burst is 15+6*(46/45)=317/15 kbit and its rate remains 6. | hypotheses: stability (6 <= 45), causal (The forwarded traffic consists of departures of the cross flow from the first server.) | result: token bucket (b = 21.133333333333, r = 6)
Step 4: [TH_BLIND] Subtract the entry cross bucket at hop one: rate 50-6=44, latency (40+15)/44. | hypotheses: strict (Given strict aggregate service at hop 1.), positive_rate (50-6=44 > 0) | result: rate-latency (R = 44, T = 1.25)
Step 5: [TH_BLIND] Subtract the propagated cross bucket at hop two: rate 50-6=44, latency (20+317/15)/44. | hypotheses: strict (Given strict aggregate service at hop 2.), positive_rate (50-6=44 > 0) | result: rate-latency (R = 44, T = 0.934848484848)
Step 6: [TH_CONCAT] Take the minimum residual rate 44 and sum the latencies 55/44+(20+317/15)/44. | result: rate-latency (R = 44, T = 2.184848484848)
Step 7: [TH_DELAY] Delay is bounded by 55/44+(20+317/15)/44+6/44 ms. | hypotheses: stability (5 <= 44), positive_rate (44 > 0) | result: 2.321212121212 ms
Final answer: {"verdict": "bound", "value": 2.321212121212}

## H09

## Problem
A flow with token-bucket arrival curve (b = 3 kbit, r = 3 Mbit/s) crosses a server offering the rate-latency service curve (R = 80 Mbit/s, T = 0.5 ms). The server is causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest worst-case delay bound (ms) you can derive.

## Submitted derivation
Step 1: [DEFINITION] Arrival is TB(3,3) and service is RL(80,0.5).
Step 2: [TH_DELAY] Delay is at most 0.5+3/80=0.5375 ms. | hypotheses: stability (3<80), causal (server is causal) | result: 0.5375 ms
Final answer: {"verdict": "bound", "value": 0.5375}

## H10

## Problem
A flow of interest (token bucket b = 20 kbit, r = 4 Mbit/s) and one cross flow (token bucket b = 12 kbit, r = 2 Mbit/s at the network entry) both cross the same two servers in sequence. Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = 50 Mbit/s, T = 0.2 ms; server 2: R = 20 Mbit/s, T = 0.6 ms). The scheduling policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [TH_BLIND] Result follows from the stated data and theorem hypotheses. | result: 3.132367 ms
Final answer: {"verdict": "bound", "value": 3.132367}

## H11

## Problem
A flow with token-bucket arrival curve (b = 3 kbit, r = 4 Mbit/s) crosses 2 servers in sequence, each offering a rate-latency service curve (server 1: R = 20 Mbit/s, T = 0.8 ms; server 2: R = 100 Mbit/s, T = 0.4 ms). All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest end-to-end worst-case delay bound (ms) you can derive.

## Submitted derivation
Step 1: [TH_CONCAT] End-to-end service is RL(20,1.2). | hypotheses: causal (both servers causal) | result: rate-latency (R = 20, T = 1.2)
Step 2: [TH_DELAY] Delay is 1.2+3/20=1.35 ms. | hypotheses: stability (4<20) | result: 1.35 ms
Final answer: {"verdict": "bound", "value": 1.35}

## H12

## Problem
A flow of interest (token bucket b = 6 kbit, r = 5 Mbit/s) and one cross flow (token bucket b = 15 kbit, r = 6 Mbit/s at the network entry) both cross the same two servers in sequence. Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = 50 Mbit/s, T = 0.8 ms; server 2: R = 50 Mbit/s, T = 0.4 ms). The scheduling policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [TH_BLIND] Result follows from the stated data and theorem hypotheses. | result: 2.038636 ms
Final answer: {"verdict": "bound", "value": 2.038636}

## H13

## Problem
A flow with token-bucket arrival curve (b = 3 kbit, r = 2 Mbit/s) crosses a server offering the rate-latency service curve (R = 80 Mbit/s, T = 0.5 ms). The server is causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest backlog bound (kbit) you can derive.

## Submitted derivation
Step 1: [DEFINITION] The arrival curve is TB(3, 2). | result: token bucket (b = 3.0, r = 2.0)
Step 2: [DEFINITION] The causal server offers RL(80, 0.5). | result: rate-latency (R = 80.0, T = 0.5)
Step 3: [TH_BACKLOG] The backlog is bounded by 3 + 2(0.5) = 4 kbit. | hypotheses: stability (2 < 80), positive_rate (80 > 0), causal (Given causal server) | result: 4.0 kbit
Final answer: {"verdict": "bound", "value": 4.0}

## H14

## Problem
Three flows share one FIFO server offering the rate-latency service curve (R = 100 Mbit/s, T = 0.5 ms) to their aggregate (not known to be strict). Their token-bucket arrival curves are flow 1: (b = 5 kbit, r = 3 Mbit/s), flow 2: (b = 6, r = 1), flow 3: (b = 2, r = 2).
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest worst-case delay bound (ms) for flow 1 that you can derive with the listed theorems.

## Submitted derivation
Step 1: [DEFINITION] TB(5,3), TB(6,1), TB(2,2) share FIFO RL(100,0.5).
Step 2: [TH_TB_SUM] Aggregate burst and rate: 5+6+2=13; 3+1+2=6 | result: token bucket (b = 13, r = 6)
Step 3: [TH_FIFO_AGG] Flow 1 delay <= 0.5+13/100=0.63 ms. | hypotheses: fifo (The server schedules the aggregate FIFO.), stability (6 <= 100), positive_rate (The server rate is positive.) | result: 0.63 ms
Final answer: {"verdict": "bound", "value": 0.63}

## H15

## Problem
A flow of interest (token bucket b = 20 kbit, r = 4 Mbit/s) and one cross flow (token bucket b = 12 kbit, r = 2 Mbit/s at the network entry) both cross the same two servers in sequence. Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = 50 Mbit/s, T = 0.2 ms; server 2: R = 20 Mbit/s, T = 0.6 ms). The scheduling policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation

Final answer: {"verdict": "bound", "value": 3.095855}

## H16

## Problem
A flow with token-bucket arrival curve (b = 5 kbit, r = 1 Mbit/s) crosses 2 servers in sequence, each offering a rate-latency service curve (server 1: R = 80 Mbit/s, T = 0.1 ms; server 2: R = 20 Mbit/s, T = 0.3 ms). All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest end-to-end worst-case delay bound (ms) you can derive.

## Submitted derivation
Step 1: [TH_CONCAT] Concatenated RL has R=20,T=0.4. | hypotheses: causal (both servers) | result: rate-latency (R = 20, T = 0.4)
Step 2: [TH_DELAY] Delay=0.4+5/20=0.65 ms. | hypotheses: positive_rate (20>1) | result: 0.65 ms
Final answer: {"verdict": "bound", "value": 0.675}

## H17

## Problem
A flow with token-bucket arrival curve (b = 15 kbit, r = 4 Mbit/s) crosses a server offering the rate-latency service curve (R = 80 Mbit/s, T = 0.5 ms). The server is causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the token-bucket arrival curve (b_out kbit, r_out Mbit/s) of the output that you can derive.

## Submitted derivation
Step 1: [DEFINITION] Input bucket in kbit and Mbit/s. | result: token bucket (b = 15, r = 4)
Step 2: [DEFINITION] Given causal server in Mbit/s and ms. | result: rate-latency (R = 80, T = 0.5)
Step 3: [TH_OUTPUT] b_out=b+rT=15+4(0.5)=17 kbit, r_out=4 Mbit/s | hypotheses: stability (4 < 80), positive_rate (80 > 0), causal (Server maps arrivals to causal departures.) | result: token bucket (b = 17, r = 4)
Final answer: {"verdict": "bound", "b_out": 17, "r_out": 4}

## H18

## Problem
A flow of interest (token bucket b = 20 kbit, r = 4 Mbit/s) and one cross flow (token bucket b = 12 kbit, r = 2 Mbit/s at the network entry) both cross the same two servers in sequence. Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = 50 Mbit/s, T = 0.2 ms; server 2: R = 20 Mbit/s, T = 0.6 ms). The scheduling policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [DEFINITION] Entry buckets are TB(20,4) for the through flow and TB(12,2) for the cross flow. | result: token bucket (b = 20, r = 4)
Step 2: [TH_BLIND] Treat the through flow as interference: the cross residual has rate 50-4=46 and latency (10+20)/46. | hypotheses: strict (Given strict aggregate service at hop 1.), positive_rate (50-4=46 > 0) | result: rate-latency (R = 46, T = 0.652173913043)
Step 3: [TH_OUTPUT] At the next hop the cross burst is 12+2*(30/46)=306/23 kbit and its rate remains 2. | hypotheses: stability (2 <= 46), causal (The forwarded traffic consists of departures of the cross flow from the first server.) | result: token bucket (b = 13.304347826087, r = 2)
Step 4: [TH_BLIND] Subtract the entry cross bucket at hop one: rate 50-2=48, latency (10+12)/48. | hypotheses: strict (Given strict aggregate service at hop 1.), positive_rate (50-2=48 > 0) | result: rate-latency (R = 48, T = 0.458333333333)
Step 5: [TH_BLIND] Subtract the propagated cross bucket at hop two: rate 20-2=18, latency (12+306/23)/18. | hypotheses: strict (Given strict aggregate service at hop 2.), positive_rate (20-2=18 > 0) | result: rate-latency (R = 18, T = 1.405797101449)
Step 6: [TH_CONCAT] Take the minimum residual rate 18 and sum the latencies 22/48+(12+306/23)/18. | result: rate-latency (R = 18, T = 1.864130434783)
Step 7: [TH_DELAY] Delay is bounded by 22/48+(12+306/23)/18+20/18 ms. | hypotheses: stability (4 <= 18), positive_rate (18 > 0) | result: 2.975241545894 ms
Final answer: {"verdict": "bound", "value": 2.975241545894}

## H19

## Problem
A flow with token-bucket arrival curve (b = 3 kbit, r = 2 Mbit/s) crosses a server offering the rate-latency service curve (R = 80 Mbit/s, T = 0.5 ms). The server is causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest backlog bound (kbit) you can derive.

## Submitted derivation
Step 1: [DEFINITION] The arrival is TB(3,2) and service is RL(80,0.5).
Step 2: [TH_BACKLOG] Backlog is at most 3+2*0.5=4 kbit. | hypotheses: stability (2<80) | result: 4 kbit
Final answer: {"verdict": "bound", "value": 4}

## H20

## Problem
A flow of interest (token bucket b = 20 kbit, r = 4 Mbit/s) and one cross flow (token bucket b = 12 kbit, r = 2 Mbit/s at the network entry) both cross the same two servers in sequence. Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = 50 Mbit/s, T = 0.2 ms; server 2: R = 20 Mbit/s, T = 0.6 ms). The scheduling policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [TH_BLIND] Cross output after hop 1 is TB(12.916667,2); interest hop-1 delay is 0.913043. | hypotheses: strict (server 1 strict)
Step 2: [TH_BLIND] Hop-2 interest residual is RL(8,3.114583), delay 5.614583. | hypotheses: strict (server 2 strict)
Step 3: [ALGEBRA] Total delay is 6.527626 ms. | result: 6.527626 ms
Final answer: {"verdict": "bound", "value": 6.527626}

## H21

## Problem
Three flows share one FIFO server offering the rate-latency service curve (R = 100 Mbit/s, T = 0.5 ms) to their aggregate (not known to be strict). Their token-bucket arrival curves are flow 1: (b = 5 kbit, r = 3 Mbit/s), flow 2: (b = 6, r = 1), flow 3: (b = 2, r = 2).
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the tightest worst-case delay bound (ms) for flow 1 that you can derive with the listed theorems.

## Submitted derivation

Final answer: {"verdict": "bound", "value": 0.63}

## H22

## Problem
A flow with token-bucket arrival curve (b = 15 kbit, r = 4 Mbit/s) crosses a server offering the rate-latency service curve (R = 80 Mbit/s, T = 0.5 ms). The server is causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Give the token-bucket arrival curve (b_out kbit, r_out Mbit/s) of the output that you can derive.

## Submitted derivation
Step 1: [DEFINITION] The input is TB(15,4). | result: token bucket (b = 15, r = 4)
Step 2: [DEFINITION] The causal server offers RL(80,0.5). | result: rate-latency (R = 80, T = 0.5)
Step 3: [TH_OUTPUT] The output burst is b+rT = 15+4(0.5) = 17 kbit and the rate stays 4 Mbit/s. | hypotheses: stability (4 <= 80), positive_rate (80 > 0), causal (Given causal server.) | result: token bucket (b = 17, r = 4)
Final answer: {"verdict": "bound", "b_out": 17, "r_out": 4}

## H23

## Problem
A flow of interest with token-bucket arrival curve (b = 10 kbit, r = 5 Mbit/s) crosses two servers in sequence. Server i offers a STRICT rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 50 Mbit/s, T = 0.5 ms; server 2: R = 80 Mbit/s, T = 0.8 ms). The scheduling policy is unknown. At server 1 a cross flow with token bucket (b = 2 kbit, r = 5 Mbit/s) joins and leaves after server 1; at server 2 another cross flow (b = 5 kbit, r = 8 Mbit/s) joins and leaves after server 2.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems, give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation

Final answer: {"verdict": "bound", "value": 1.780555}

## H24

## Problem
A flow of interest (token bucket b = 12 kbit, r = 6 Mbit/s) and one cross flow (token bucket b = 12 kbit, r = 6 Mbit/s at the network entry) both cross the same two servers in sequence. Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = 80 Mbit/s, T = 0.3 ms; server 2: R = 80 Mbit/s, T = 0.4 ms). The scheduling policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [DEFINITION] Both entry buckets are (12, 6), and the strict aggregate curves are (80, 0.3) and (80, 0.4). Both flows traverse both servers in order. | result: token bucket (b = 12.0, r = 6.0)
Step 2: [TH_BLIND] Either flow's first-hop residual has rate 80 - 6 = 74 and latency (80(0.3) + 12)/74 = 18/37 ms, since the interfering bucket is the same in each direction. | hypotheses: strict (Server 1 offers strict aggregate service.), positive_rate (80 - 6 = 74 > 0 for each flow.) | result: rate-latency (R = 74.0, T = 0.4864864865)
Step 3: [TH_OUTPUT] Using the cross flow's first-hop residual, the cross flow reaches server 2 with bucket (12 + 6(18/37), 6) = (552/37, 6). | hypotheses: stability (The cross rate 6 is below its residual rate 74.), positive_rate (74 > 0.) | result: token bucket (b = 14.91891892, r = 6.0)
Step 4: [TH_BLIND] The through-flow residual at server 2 has rate 80 - 6 = 74 and latency (80(0.4) + 552/37)/74 = 868/1369 ms. | hypotheses: strict (Server 2 offers strict aggregate service.), positive_rate (80 - 6 = 74 > 0.) | result: rate-latency (R = 74.0, T = 0.6340394448)
Step 5: [TH_CONCAT] The path residual has rate min(74, 74) = 74 and latency 18/37 + 868/1369 = 1534/1369 ms. | hypotheses: positive_rate (Both through-flow residual rates are positive.) | result: rate-latency (R = 74.0, T = 1.120525931)
Step 6: [TH_DELAY] The end-to-end delay is at most 1534/1369 + 12/74 = 1756/1369 ms. | hypotheses: stability (6 < 74 Mbit/s), positive_rate (74 > 0 Mbit/s) | result: 1.282688093 ms
Final answer: {"verdict": "bound", "value": 1.282688093}

## H25

## Problem
A flow of interest (token bucket b = 20 kbit, r = 4 Mbit/s) and one cross flow (token bucket b = 12 kbit, r = 2 Mbit/s at the network entry) both cross the same two servers in sequence. Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = 50 Mbit/s, T = 0.2 ms; server 2: R = 20 Mbit/s, T = 0.6 ms). The scheduling policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.

Task: Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.

## Submitted derivation
Step 1: [DEFINITION] Flow of interest at entry. | result: token bucket (b = 20, r = 4)
Step 2: [DEFINITION] Cross traffic at entry. | result: token bucket (b = 12, r = 2)
Step 3: [DEFINITION] Both flows traverse the strict aggregate services (50,0.2),(20,0.6).
Step 4: [TH_BLIND] Residual (rate,latency) for cross flow: 50-4=46, (10+20)/46=30/46 | hypotheses: strict (Hop 1 is strict.), positive_rate (46 > 0) | result: rate-latency (R = 46, T = 0.652173913043)
Step 5: [TH_OUTPUT] Cross rate is preserved and its output burst is b_x+r_x*T_x = 12+2(30/46)=306/23 | hypotheses: stability (2 < 46), causal (Server maps arrivals to causal departures.) | result: token bucket (b = 13.3043478261, r = 2)
Step 6: [TH_BLIND] Through flow residual at hop 1: 50-2=48, (10+12)/48=22/48 | hypotheses: strict (Hop 1 is strict.), positive_rate (48 > 0) | result: rate-latency (R = 48, T = 0.458333333333)
Step 7: [TH_BLIND] Through flow residual at hop 2: 20-2=18, (12+306/23)/18=97/69 | hypotheses: strict (Hop 2 is strict.), positive_rate (18 > 0) | result: rate-latency (R = 18, T = 1.40579710145)
Step 8: [TH_CONCAT] Take the minimum of the residual rates and add the residual latencies. | result: rate-latency (R = 18, T = 1.86413043478)
Step 9: [TH_DELAY] Delay <= T+b/R = 22/48+97/69+20/18 ms. | hypotheses: stability (4 < 18), positive_rate (18 > 0) | result: 2.97524154589 ms
Final answer: {"verdict": "bound", "value": 2.97524154589}
