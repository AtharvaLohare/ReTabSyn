# Lever check: hotel

**No escalation**

Protocol §10.1. Z is found on the **training rows only**; the gap is decomposed on
B's model-setting pool. The weights are the rules' training-side region shares, and
the truth is the 1,000-row target t_k: the test split is not read here.

A rule is `mix` when the mix term is larger in absolute value than the within-stratum
term. If `mix` rules carry more than 50% of the weighted gap, pairs on the consequent
column cannot fix the rule and the method has to be adapted with the user
(`research_spec.md` §6.1).

## Per seed

| seed | target rules | within | mix | no Z | mix share of gap | within share | no-Z share | escalate |
|---|---|---|---|---|---|---|---|---|
| 0 | 165 | 34 | 16 | 115 | 0.1327 | 0.0673 | 0.8000 | False |
| 1 | 222 | 23 | 10 | 189 | 0.0151 | 0.0172 | 0.9676 | False |
| 2 | 144 | 23 | 7 | 114 | 0.0366 | 0.0553 | 0.9081 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9662 | 0.7775 | 0.5759 | -0.2016 | 0.0182 | -0.2198 |
| 0 | {deposit_type=Non Refund} -> {hotel=City Hotel} | meal | 0.8729 | 0.9237 | 0.9415 | 0.0178 | -0.0192 | 0.0370 |
| 0 | {is_canceled=canceled, total_of_special_requests=0} -> {assigned_room_type=A} | reserved_room_type | 0.9821 | 0.8214 | 0.6800 | -0.1414 | 0.0112 | -0.1526 |
| 0 | {hotel=City Hotel, is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9774 | 0.8491 | 0.5785 | -0.2705 | 0.0101 | -0.2807 |
| 0 | {is_canceled=canceled, stays_in_weekend_nights=0} -> {assigned_room_type=A} | reserved_room_type | 0.9444 | 0.8278 | 0.7301 | -0.0977 | 0.0191 | -0.1168 |
| 0 | {hotel=City Hotel, lead_time=>=192} -> {assigned_room_type=A} | reserved_room_type | 0.9500 | 0.9071 | 0.7337 | -0.1735 | 0.0273 | -0.2008 |
| 0 | {hotel=City Hotel, market_segment=Offline TA/TO} -> {reserved_room_type=A} | adults | 0.9923 | 0.9538 | 0.9550 | 0.0011 | -0.0029 | 0.0040 |
| 0 | {is_canceled=canceled, stays_in_week_nights=2} -> {assigned_room_type=A} | reserved_room_type | 0.9669 | 0.8678 | 0.7986 | -0.0692 | 0.0293 | -0.0985 |
| 0 | {is_canceled=canceled, lead_time=>=192} -> {assigned_room_type=A} | reserved_room_type | 0.9722 | 0.9167 | 0.7304 | -0.1863 | -0.0070 | -0.1792 |
| 0 | {is_canceled=canceled, lead_time=>=192} -> {reserved_room_type=A} | assigned_room_type | 0.9722 | 0.9167 | 0.7304 | -0.1863 | -0.0070 | -0.1792 |
| 0 | {is_canceled=canceled, market_segment=Groups} -> {assigned_room_type=A} | reserved_room_type | 0.9574 | 0.9362 | 1.0000 | 0.0638 | 0.0222 | 0.0416 |
| 0 | {market_segment=Groups, stays_in_weekend_nights=0} -> {deposit_type=Non Refund} | customer_type | 0.9867 | 0.6667 | 0.9161 | 0.2495 | 0.0332 | 0.2163 |
| 0 | {adr=<64.2, is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9143 | 0.8714 | 0.8311 | -0.0403 | 0.0364 | -0.0767 |
| 0 | {market_segment=Groups, stays_in_week_nights=2} -> {deposit_type=Non Refund} | customer_type | 0.9853 | 0.6324 | 0.9043 | 0.2719 | 0.0381 | 0.2339 |
| 0 | {market_segment=Groups, stays_in_weekend_nights=>=2} -> {customer_type=Transient-Party} | deposit_type | 0.9512 | 0.7805 | 1.0000 | 0.2195 | 0.0323 | 0.1873 |
| 0 | {adr=<64.2, stays_in_week_nights=>=4} -> {hotel=Resort Hotel} | reserved_room_type | 1.0000 | 0.9722 | 0.9735 | 0.0013 | -0.0002 | 0.0016 |
| 1 | {adr=[85,107.1), hotel=City Hotel} -> {reserved_room_type=A} | assigned_room_type | 0.8580 | 0.9172 | 0.9829 | 0.0658 | 0.0001 | 0.0657 |
| 1 | {adr=[85,107.1), assigned_room_type=A} -> {hotel=City Hotel} | meal | 0.9038 | 0.9295 | 0.9394 | 0.0099 | -0.0166 | 0.0265 |
| 1 | {hotel=City Hotel, market_segment=Offline TA/TO} -> {reserved_room_type=A} | assigned_room_type | 0.8286 | 0.9429 | 0.9938 | 0.0509 | 0.0042 | 0.0467 |
| 1 | {customer_type=Transient, market_segment=Groups} -> {deposit_type=Non Refund} | is_canceled | 0.9595 | 0.9324 | 0.9911 | 0.0586 | 0.0192 | 0.0394 |
| 1 | {adr=>=135.9, reserved_room_type=D} -> {market_segment=Online TA} | distribution_channel | 0.9848 | 0.8333 | 0.9583 | 0.1250 | 0.0333 | 0.0917 |
| 1 | {assigned_room_type=A, total_of_special_requests=>=2} -> {market_segment=Online TA} | distribution_channel | 0.9394 | 0.9091 | 0.9880 | 0.0789 | 0.0203 | 0.0587 |
| 1 | {adr=[63.472,85), market_segment=Groups} -> {customer_type=Transient-Party} | deposit_type | 0.9167 | 0.6667 | 0.9633 | 0.2967 | 0.0284 | 0.2683 |
| 1 | {adr=>=135.9, total_of_special_requests=>=2} -> {market_segment=Online TA} | distribution_channel | 1.0000 | 0.8958 | 0.9956 | 0.0998 | -0.0029 | 0.1027 |
| 1 | {distribution_channel=Corporate, hotel=City Hotel} -> {adults=[1,3)} | is_canceled | 0.8148 | 0.8889 | 1.0000 | 0.1111 | 0.0455 | 0.0657 |
| 1 | {distribution_channel=Corporate, hotel=City Hotel} -> {market_segment=Corporate} | assigned_room_type | 0.8148 | 0.8889 | 1.0000 | 0.1111 | 0.0455 | 0.0657 |
| 2 | {is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9918 | 0.7644 | 0.7574 | -0.0070 | 0.0118 | -0.0188 |
| 2 | {hotel=City Hotel, is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9811 | 0.8226 | 0.6991 | -0.1236 | 0.0156 | -0.1392 |
| 2 | {adr=[85,105), hotel=City Hotel} -> {reserved_room_type=A} | assigned_room_type | 0.8889 | 0.9150 | 0.9515 | 0.0364 | -0.0115 | 0.0479 |
| 2 | {adr=[85,105), hotel=City Hotel} -> {assigned_room_type=A} | reserved_room_type | 0.9935 | 0.8889 | 0.9515 | 0.0626 | 0.0250 | 0.0376 |
| 2 | {is_canceled=canceled, lead_time=>=188} -> {assigned_room_type=A} | reserved_room_type | 0.9649 | 0.8860 | 0.9307 | 0.0448 | 0.0113 | 0.0335 |
| 2 | {assigned_room_type=D, is_canceled=canceled} -> {reserved_room_type=D} | meal | 0.8491 | 0.9245 | 0.9655 | 0.0410 | 0.0100 | 0.0310 |
| 2 | {reserved_room_type=D, total_of_special_requests=[1,2)} -> {assigned_room_type=D} | hotel | 1.0000 | 0.9773 | 1.0000 | 0.0227 | 0.0035 | 0.0193 |

