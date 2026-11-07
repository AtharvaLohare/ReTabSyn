# Lever check: mushroom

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
| 0 | 952 | 141 | 411 | 400 | 0.4304 | 0.0684 | 0.5012 | False |
| 1 | 861 | 168 | 349 | 344 | 0.3984 | 0.1188 | 0.4828 | False |
| 2 | 988 | 251 | 380 | 357 | 0.3413 | 0.1994 | 0.4593 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {bruises=no} -> {ring-type=evanescent} | stalk-shape | 1.0000 | 0.5447 | 0.4616 | -0.0830 | -0.0080 | -0.0750 |
| 0 | {stalk-shape=tapering} -> {ring-type=evanescent} | bruises | 1.0000 | 0.5518 | 0.4398 | -0.1120 | -0.0109 | -0.1012 |
| 0 | {ring-type=pendant} -> {stalk-surface-above-ring=smooth} | stalk-surface-below-ring | 0.9081 | 0.9102 | 0.9991 | 0.0889 | 0.0426 | 0.0463 |
| 0 | {class=poisonous} -> {bruises=no} | habitat | 0.8120 | 0.8376 | 0.9509 | 0.1133 | -0.0025 | 0.1159 |
| 0 | {bruises=yes} -> {stalk-surface-above-ring=smooth} | stalk-surface-below-ring | 0.9459 | 0.9410 | 0.9993 | 0.0583 | 0.0267 | 0.0316 |
| 0 | {bruises=yes} -> {ring-type=pendant} | population | 1.0000 | 0.9287 | 0.9903 | 0.0616 | -0.0080 | 0.0696 |
| 0 | {habitat=woods} -> {stalk-surface-below-ring=smooth} | ring-type | 0.8238 | 0.7073 | 0.9835 | 0.2761 | 0.1043 | 0.1718 |
| 0 | {habitat=woods} -> {ring-type=pendant} | odor | 0.9919 | 0.6369 | 0.8020 | 0.1651 | 0.0199 | 0.1452 |
| 0 | {ring-type=evanescent} -> {bruises=no} | ring-number | 1.0000 | 0.9176 | 0.9848 | 0.0672 | 0.0202 | 0.0470 |
| 0 | {ring-type=evanescent} -> {gill-color=buff} | odor | 1.0000 | 0.5739 | 0.4978 | -0.0761 | -0.0002 | -0.0759 |
| 0 | {stalk-surface-above-ring=silky} -> {ring-type=large} | spore-print-color | 1.0000 | 0.5265 | 0.0737 | -0.4528 | 0.0000 | -0.4528 |
| 0 | {stalk-surface-below-ring=silky} -> {ring-type=large} | spore-print-color | 1.0000 | 0.5390 | 0.1419 | -0.3971 | 0.0000 | -0.3971 |
| 0 | {spore-print-color=white} -> {bruises=no} | habitat | 1.0000 | 0.8858 | 0.9258 | 0.0400 | -0.0352 | 0.0751 |
| 0 | {spore-print-color=white} -> {gill-color=buff} | odor | 1.0000 | 0.6990 | 0.7434 | 0.0444 | -0.0005 | 0.0449 |
| 0 | {gill-size=narrow} -> {bruises=no} | odor | 0.9895 | 0.8746 | 0.9877 | 0.1131 | 0.0154 | 0.0978 |
| 0 | {gill-size=narrow} -> {ring-type=evanescent} | spore-print-color | 0.9861 | 0.7352 | 0.3553 | -0.3799 | -0.0066 | -0.3733 |
| 0 | {gill-size=narrow} -> {gill-color=buff} | stalk-shape | 1.0000 | 0.7038 | 0.3414 | -0.3624 | -0.0018 | -0.3606 |
| 0 | {habitat=grasses} -> {stalk-color-above-ring=white} | stalk-color-below-ring | 1.0000 | 0.8208 | 0.9998 | 0.1791 | 0.0000 | 0.1791 |
| 0 | {habitat=grasses} -> {gill-spacing=crowded} | odor | 1.0000 | 0.5448 | 0.6545 | 0.1097 | 0.0138 | 0.0959 |
| 0 | {odor=foul} -> {bruises=no} | ring-type | 1.0000 | 0.8514 | 0.3889 | -0.4626 | 0.0229 | -0.4854 |
| 0 | {odor=foul} -> {ring-type=large} | stalk-shape | 1.0000 | 0.5761 | 0.0588 | -0.5173 | -0.0444 | -0.4729 |
| 0 | {stalk-color-below-ring=pink} -> {gill-color=buff} | gill-size | 1.0000 | 0.4680 | 0.5635 | 0.0955 | -0.0120 | 0.1075 |
| 0 | {spore-print-color=black} -> {stalk-surface-above-ring=smooth} | stalk-surface-below-ring | 0.8755 | 0.9129 | 0.9982 | 0.0854 | 0.0326 | 0.0528 |
| 0 | {spore-print-color=chocolate} -> {bruises=no} | cap-surface | 1.0000 | 0.8000 | 0.3393 | -0.4607 | 0.2250 | -0.6857 |
| 0 | {spore-print-color=chocolate} -> {stalk-surface-above-ring=silky} | bruises | 1.0000 | 0.7756 | 0.0750 | -0.7006 | -0.2539 | -0.4467 |
| 0 | {spore-print-color=chocolate} -> {stalk-surface-below-ring=silky} | bruises | 1.0000 | 0.7756 | 0.0750 | -0.7006 | -0.2539 | -0.4467 |
| 0 | {spore-print-color=chocolate} -> {ring-type=large} | bruises | 1.0000 | 0.7756 | 0.0750 | -0.7006 | -0.2539 | -0.4467 |
| 0 | {cap-color=red} -> {gill-color=buff} | bruises | 1.0000 | 0.5419 | 0.2636 | -0.2783 | -0.0480 | -0.2303 |
| 0 | {gill-spacing=crowded} -> {bruises=no} | odor | 0.9831 | 0.9492 | 0.9997 | 0.0505 | 0.0048 | 0.0457 |
| 0 | {habitat=paths} -> {bruises=no} | ring-type | 1.0000 | 0.9015 | 0.4525 | -0.4490 | 0.0000 | -0.4490 |
| 0 | {cap-color=yellow} -> {ring-type=large} | odor | 1.0000 | 0.5840 | 0.0037 | -0.5803 | -0.0095 | -0.5709 |
| 0 | {cap-color=yellow} -> {stalk-surface-below-ring=silky} | odor | 1.0000 | 0.5840 | 0.0039 | -0.5801 | -0.0093 | -0.5709 |
| 0 | {habitat=leaves} -> {ring-type=evanescent} | gill-attachment | 1.0000 | 0.7404 | 0.2307 | -0.5097 | -0.0068 | -0.5029 |
| 0 | {habitat=leaves} -> {gill-color=buff} | odor | 1.0000 | 0.6923 | 0.2199 | -0.4724 | -0.0008 | -0.4716 |
| 0 | {stalk-surface-below-ring=fibrous} -> {gill-spacing=crowded} | ring-type | 1.0000 | 0.6932 | 0.3282 | -0.3649 | -0.1221 | -0.2428 |
| 0 | {stalk-surface-below-ring=fibrous} -> {ring-type=evanescent} | gill-spacing | 1.0000 | 0.6932 | 0.4504 | -0.2428 | 0.0904 | -0.3332 |
| 0 | {gill-color=gray} -> {stalk-surface-below-ring=silky} | spore-print-color | 0.8471 | 0.6941 | 0.0000 | -0.6941 | 0.0000 | -0.6941 |
| 0 | {gill-color=gray} -> {ring-type=large} | stalk-color-above-ring | 1.0000 | 0.6118 | 0.0000 | -0.6118 | 0.0000 | -0.6118 |
| 0 | {gill-color=chocolate} -> {bruises=no} | ring-type | 0.9877 | 0.8642 | 1.0000 | 0.1358 | 0.0000 | 0.1358 |
| 0 | {gill-color=chocolate} -> {ring-type=large} | stalk-shape | 1.0000 | 0.5185 | 0.0000 | -0.5185 | -0.0109 | -0.5076 |
| 0 | {stalk-surface-above-ring=fibrous} -> {gill-spacing=crowded} | bruises | 1.0000 | 0.6923 | 0.7627 | 0.0704 | -0.0847 | 0.1551 |
| 0 | {stalk-surface-above-ring=fibrous} -> {ring-type=evanescent} | bruises | 1.0000 | 0.6923 | 0.7966 | 0.1043 | -0.0508 | 0.1551 |
| 0 | {gill-color=purple} -> {bruises=yes} | odor | 1.0000 | 0.8421 | 0.2565 | -0.5856 | -0.0906 | -0.4949 |
| 0 | {gill-attachment=attached} -> {cap-surface=smooth} | cap-color | 0.9310 | 0.8966 | 0.9976 | 0.1011 | 0.0394 | 0.0617 |
| 0 | {gill-attachment=attached} -> {stalk-color-above-ring=orange} | cap-color | 0.9310 | 0.8966 | 1.0000 | 0.1034 | 0.0417 | 0.0617 |
| 0 | {gill-spacing=close, stalk-shape=tapering} -> {bruises=yes} | gill-size | 1.0000 | 0.5501 | 0.6996 | 0.1495 | 0.0165 | 0.1330 |
| 0 | {gill-spacing=close, stalk-color-above-ring=white} -> {ring-type=pendant} | spore-print-color | 0.8832 | 0.6624 | 0.9550 | 0.2926 | 0.0139 | 0.2787 |
| 0 | {bruises=no, class=poisonous} -> {gill-color=buff} | stalk-shape | 1.0000 | 0.5153 | 0.6575 | 0.1422 | -0.0018 | 0.1440 |
| 0 | {class=edible, ring-type=pendant} -> {stalk-surface-above-ring=smooth} | stalk-surface-below-ring | 0.9424 | 0.9503 | 0.9995 | 0.0492 | 0.0231 | 0.0261 |
| 0 | {gill-size=broad, stalk-color-above-ring=white} -> {bruises=yes} | gill-spacing | 1.0000 | 0.5989 | 0.7285 | 0.1296 | -0.0049 | 0.1345 |

(1140 such rules in all; the full list is in `lever_check.json`.)

