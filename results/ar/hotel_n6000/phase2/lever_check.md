# Lever check: hotel_n6000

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
| 0 | 359 | 63 | 28 | 268 | 0.0880 | 0.0468 | 0.8653 | False |
| 1 | 400 | 43 | 20 | 337 | 0.0171 | 0.0186 | 0.9643 | False |
| 2 | 536 | 52 | 25 | 459 | 0.0443 | 0.0646 | 0.8910 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {is_canceled=canceled, total_of_special_requests=0} -> {assigned_room_type=A} | reserved_room_type | 0.9994 | 0.7840 | 0.6146 | -0.1694 | 0.0108 | -0.1803 |
| 0 | {hotel=City Hotel, is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9994 | 0.7988 | 0.6276 | -0.1712 | 0.0118 | -0.1831 |
| 0 | {adr=[85,105.312), hotel=City Hotel} -> {reserved_room_type=A} | assigned_room_type | 0.8222 | 0.9068 | 0.9350 | 0.0281 | -0.0258 | 0.0539 |
| 0 | {is_canceled=canceled, stays_in_weekend_nights=0} -> {assigned_room_type=A} | reserved_room_type | 0.9990 | 0.7996 | 0.6545 | -0.1451 | 0.0148 | -0.1599 |
| 0 | {customer_type=Transient-Party, hotel=City Hotel} -> {reserved_room_type=A} | market_segment | 0.8366 | 0.9257 | 1.0000 | 0.0743 | 0.0207 | 0.0536 |
| 0 | {hotel=City Hotel, lead_time=>=182} -> {reserved_room_type=A} | assigned_room_type | 0.8494 | 0.8904 | 0.7110 | -0.1793 | -0.0820 | -0.0973 |
| 0 | {hotel=City Hotel, lead_time=>=182} -> {assigned_room_type=A} | reserved_room_type | 0.9988 | 0.8494 | 0.7110 | -0.1384 | 0.0335 | -0.1719 |
| 0 | {adr=[65,85), hotel=City Hotel} -> {reserved_room_type=A} | assigned_room_type | 0.8368 | 0.9383 | 0.9574 | 0.0191 | -0.0278 | 0.0469 |
| 0 | {is_canceled=canceled, stays_in_week_nights=2} -> {assigned_room_type=A} | reserved_room_type | 0.9854 | 0.8146 | 0.7329 | -0.0817 | 0.0117 | -0.0934 |
| 0 | {is_canceled=canceled, lead_time=>=182} -> {assigned_room_type=A} | reserved_room_type | 0.9898 | 0.8507 | 0.6818 | -0.1689 | 0.0053 | -0.1742 |
| 0 | {market_segment=Offline TA/TO, stays_in_weekend_nights=0} -> {reserved_room_type=A} | hotel | 0.8466 | 0.9223 | 0.8575 | -0.0648 | 0.0149 | -0.0797 |
| 0 | {is_canceled=canceled, stays_in_week_nights=[1,3)} -> {assigned_room_type=A} | reserved_room_type | 0.9784 | 0.7775 | 0.7521 | -0.0254 | 0.0320 | -0.0575 |
| 0 | {is_canceled=canceled, market_segment=Offline TA/TO} -> {reserved_room_type=A} | assigned_room_type | 0.9126 | 0.9260 | 0.9571 | 0.0311 | -0.0100 | 0.0411 |
| 0 | {is_canceled=canceled, market_segment=Offline TA/TO} -> {assigned_room_type=A} | reserved_room_type | 0.9910 | 0.9013 | 0.9571 | 0.0558 | 0.0255 | 0.0303 |
| 0 | {customer_type=Transient, market_segment=Groups} -> {deposit_type=Non Refund} | is_canceled | 1.0000 | 0.9485 | 1.0000 | 0.0515 | 0.0194 | 0.0322 |
| 0 | {adr=[65,85), is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9788 | 0.8514 | 0.8438 | -0.0076 | 0.0250 | -0.0325 |
| 0 | {lead_time=>=182, stays_in_week_nights=2} -> {assigned_room_type=A} | reserved_room_type | 0.9712 | 0.8894 | 0.8846 | -0.0049 | 0.0411 | -0.0460 |
| 0 | {adr=<65, is_canceled=canceled} -> {reserved_room_type=A} | assigned_room_type | 0.8841 | 0.9169 | 0.7368 | -0.1800 | -0.0774 | -0.1026 |
| 0 | {adr=<65, is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9899 | 0.8841 | 0.7368 | -0.1473 | 0.0252 | -0.1725 |
| 0 | {market_segment=Offline TA/TO, stays_in_week_nights=2} -> {reserved_room_type=A} | hotel | 0.8549 | 0.9352 | 0.8723 | -0.0629 | -0.0171 | -0.0458 |
| 0 | {adr=<65, lead_time=>=182} -> {reserved_room_type=A} | assigned_room_type | 0.8679 | 0.9088 | 0.9455 | 0.0367 | -0.0141 | 0.0508 |
| 0 | {adr=[85,105.312), lead_time=[99,182)} -> {reserved_room_type=A} | assigned_room_type | 0.8109 | 0.8909 | 0.8973 | 0.0064 | -0.0341 | 0.0405 |
| 0 | {adr=[105.312,135), lead_time=>=182} -> {assigned_room_type=A} | reserved_room_type | 0.9917 | 0.8008 | 0.7597 | -0.0411 | 0.0292 | -0.0703 |
| 0 | {adults=>=1, market_segment=Groups} -> {customer_type=Transient-Party} | deposit_type | 1.0000 | 0.6550 | 1.0000 | 0.3450 | 0.0392 | 0.3058 |
| 0 | {arrival_date_month=October, is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9458 | 0.8227 | 0.8876 | 0.0649 | 0.0258 | 0.0391 |
| 0 | {distribution_channel=Corporate, hotel=City Hotel} -> {reserved_room_type=A} | assigned_room_type | 0.8121 | 0.9091 | 1.0000 | 0.0909 | 0.0149 | 0.0760 |
| 0 | {market_segment=Groups, stays_in_week_nights=[3,4)} -> {customer_type=Transient-Party} | deposit_type | 0.9816 | 0.6380 | 0.7823 | 0.1443 | 0.0071 | 0.1372 |
| 0 | {hotel=City Hotel, market_segment=Corporate} -> {reserved_room_type=A} | assigned_room_type | 0.8077 | 0.9103 | 1.0000 | 0.0897 | 0.0079 | 0.0818 |
| 1 | {market_segment=Groups} -> {reserved_room_type=A} | assigned_room_type | 0.8598 | 0.9371 | 0.9886 | 0.0515 | -0.0050 | 0.0565 |
| 1 | {adr=[85,106.844), hotel=City Hotel} -> {reserved_room_type=A} | assigned_room_type | 0.8260 | 0.8885 | 0.9422 | 0.0537 | -0.0130 | 0.0667 |
| 1 | {hotel=City Hotel, lead_time=>=186} -> {reserved_room_type=A} | assigned_room_type | 0.8782 | 0.9107 | 0.7701 | -0.1406 | -0.0547 | -0.0859 |
| 1 | {lead_time=>=186, total_of_special_requests=0} -> {reserved_room_type=A} | assigned_room_type | 0.8337 | 0.8750 | 0.7789 | -0.0961 | -0.0453 | -0.0507 |
| 1 | {adr=[64.08,85), hotel=City Hotel} -> {reserved_room_type=A} | assigned_room_type | 0.8329 | 0.9380 | 0.9568 | 0.0188 | -0.0255 | 0.0442 |
| 1 | {is_canceled=canceled, lead_time=>=186} -> {reserved_room_type=A} | assigned_room_type | 0.9797 | 0.8634 | 0.7508 | -0.1125 | 0.0004 | -0.1130 |
| 1 | {customer_type=Transient, market_segment=Groups} -> {deposit_type=Non Refund} | is_canceled | 1.0000 | 0.9485 | 0.9987 | 0.0502 | 0.0112 | 0.0391 |
| 1 | {adr=<64.08, is_canceled=canceled} -> {meal=BB} | stays_in_week_nights | 0.8113 | 0.9314 | 0.9204 | -0.0109 | -0.0050 | -0.0059 |
| 1 | {adr=<64.08, is_canceled=canceled} -> {reserved_room_type=A} | assigned_room_type | 0.9216 | 0.9069 | 0.9558 | 0.0489 | -0.0049 | 0.0538 |
| 1 | {is_canceled=canceled, market_segment=Offline TA/TO} -> {reserved_room_type=A} | assigned_room_type | 0.9442 | 0.9365 | 0.9431 | 0.0065 | -0.0077 | 0.0142 |
| 1 | {adr=>=135, reserved_room_type=D} -> {market_segment=Online TA} | distribution_channel | 0.9897 | 0.8179 | 0.8417 | 0.0237 | -0.0898 | 0.1135 |
| 1 | {customer_type=Transient-Party, lead_time=>=186} -> {reserved_room_type=A} | assigned_room_type | 0.8194 | 0.9136 | 0.9881 | 0.0745 | -0.0035 | 0.0780 |
| 1 | {adr=[85,106.844), stays_in_week_nights=[1,3)} -> {reserved_room_type=A} | assigned_room_type | 0.8220 | 0.8991 | 0.9145 | 0.0154 | -0.0360 | 0.0514 |
| 1 | {adr=>=135, total_of_special_requests=>=2} -> {market_segment=Online TA} | distribution_channel | 0.9925 | 0.8684 | 0.9460 | 0.0776 | 0.0157 | 0.0618 |
| 1 | {adr=[85,106.844), customer_type=Transient-Party} -> {reserved_room_type=A} | assigned_room_type | 0.8099 | 0.9087 | 0.9967 | 0.0880 | -0.0004 | 0.0884 |
| 1 | {stays_in_week_nights=2, total_of_special_requests=>=2} -> {market_segment=Online TA} | distribution_channel | 0.9803 | 0.8424 | 0.9804 | 0.1380 | 0.0260 | 0.1120 |
| 1 | {stays_in_weekend_nights=[1,2), total_of_special_requests=>=2} -> {market_segment=Online TA} | distribution_channel | 0.9851 | 0.8905 | 0.9732 | 0.0826 | 0.0249 | 0.0577 |
| 1 | {adr=<64.08, deposit_type=Non Refund} -> {meal=BB} | distribution_channel | 0.9343 | 0.9444 | 0.9781 | 0.0337 | 0.0114 | 0.0222 |
| 1 | {lead_time=[45,100), total_of_special_requests=>=2} -> {market_segment=Online TA} | distribution_channel | 0.9873 | 0.8662 | 0.9810 | 0.1148 | 0.0393 | 0.0754 |
| 1 | {is_canceled=canceled, total_of_special_requests=>=2} -> {market_segment=Online TA} | distribution_channel | 0.9032 | 0.8968 | 0.9972 | 0.1004 | 0.0211 | 0.0792 |
| 2 | {is_canceled=canceled, total_of_special_requests=0} -> {assigned_room_type=A} | reserved_room_type | 1.0000 | 0.8046 | 0.6397 | -0.1649 | 0.0128 | -0.1777 |
| 2 | {hotel=City Hotel, is_canceled=canceled} -> {assigned_room_type=A} | reserved_room_type | 0.9994 | 0.8113 | 0.6978 | -0.1136 | 0.0117 | -0.1253 |

(73 such rules in all; the full list is in `lever_check.json`.)

