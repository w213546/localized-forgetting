# Phase 2 统计分析报告

**状态：严格完整性检查通过。**

所有均值置信区间均为 pointwise 95% Student-t CI，不是同时置信区间。主检验为双侧配对 Student-t；双侧 Wilcoxon 仅为敏感性分析，不选择较小 p 值。配对差定义为 M1−M2；gap 越低越好。

H1/H2/H3 各自在其预注册族内控制 FWER=0.05；不合并三个族。逐流 Holm 仅在该流的 8 个比较内调整，不控制全部 11×8 单元。两个跨场景交互额外报告探索性二检验 Holm，不计入 H3。其余 factorial 和 ablation 检验为探索性原始 p 值。

完整配对向量、每 seed 数值、原始 routing_core 返回、冻结协议、输入哈希、缺失记录及所有精确统计量见 phase2_summary_tables.json。Markdown 为显示精度舍入；JSON 不做显示舍入。

缺失/未定义检验保持 NA；Holm 计算以 p=1 保留其预注册槽位，不把占位值当作实际检验结果。部分模式中的可用结果按真实 n 展示。

## 完整性与复现

| 项目 | 结果 |
| --- | --- |
| Core 记录数 | 1760.0000 |
| Ablation 记录数 | 600.0000 |
| 跨方法哈希检查数 | 2250.0000 |
| 漂移/anchor 哈希检查数 | 1640.0000 |
| 反事实恒等式最大残差 | 1.137e-13 |
| eta5 配对数 | 50.0000 |
| eta5 max_abs_diff | 0.0000 |

eta=5.0 仅作确定性复现，不计为独立机制比较；计时指标具有运行波动，不纳入确定性相等断言。

## 表 1 — 全部 11 流 realized oracle gap

| 方法 | 场景 | mean | std | CI95 half | median | n |
| --- | --- | --- | --- | --- | --- | --- |
| BestFixed | S0 | 715.3505 | 50.1963 | 35.9083 | 701.8644 | 10.0000 |
| BestFixed | S0_mix | 715.3505 | 50.1963 | 35.9083 | 701.8644 | 10.0000 |
| BestFixed | S1_sev | 929.1870 | 35.8639 | 25.6555 | 926.0394 | 10.0000 |
| BestFixed | S1_mod | 791.0264 | 31.1173 | 22.2600 | 789.9148 | 10.0000 |
| BestFixed | S1_unseen | 715.3505 | 50.1963 | 35.9083 | 701.8644 | 10.0000 |
| BestFixed | S2_seq | 943.8084 | 21.9619 | 15.7106 | 940.9976 | 10.0000 |
| BestFixed | S3_global | 1725.4705 | 314.0756 | 224.6761 | 1822.8813 | 10.0000 |
| BestFixed | Recovery | 822.7830 | 20.2553 | 14.4898 | 818.8836 | 10.0000 |
| BestFixed | LT_S0 | 1382.5619 | 122.9935 | 87.9842 | 1317.0353 | 10.0000 |
| BestFixed | LT_clean | 1805.0096 | 195.0072 | 139.4997 | 1904.2746 | 10.0000 |
| BestFixed | LT_drift | 1388.3520 | 137.1459 | 98.1082 | 1312.3186 | 10.0000 |
| Cheapest | S0 | 1536.8369 | 13.8697 | 9.9218 | 1536.8666 | 10.0000 |
| Cheapest | S0_mix | 1536.8369 | 13.8697 | 9.9218 | 1536.8666 | 10.0000 |
| Cheapest | S1_sev | 1528.3734 | 13.1522 | 9.4085 | 1528.2959 | 10.0000 |
| Cheapest | S1_mod | 1534.2128 | 13.5418 | 9.6872 | 1533.7575 | 10.0000 |
| Cheapest | S1_unseen | 1536.8369 | 13.8697 | 9.9218 | 1536.8666 | 10.0000 |
| Cheapest | S2_seq | 1526.9448 | 13.0219 | 9.3153 | 1526.4877 | 10.0000 |
| Cheapest | S3_global | 1522.1568 | 13.1340 | 9.3955 | 1523.1825 | 10.0000 |
| Cheapest | Recovery | 1531.6694 | 13.1836 | 9.4310 | 1532.0928 | 10.0000 |
| Cheapest | LT_S0 | 2892.6519 | 30.5797 | 21.8754 | 2894.2998 | 10.0000 |
| Cheapest | LT_clean | 2872.2996 | 31.9085 | 22.8260 | 2874.5822 | 10.0000 |
| Cheapest | LT_drift | 2887.9421 | 29.8919 | 21.3834 | 2888.3261 | 10.0000 |
| Stationary_kNN | S0 | 701.7312 | 16.6057 | 11.8790 | 698.7344 | 10.0000 |
| Stationary_kNN | S0_mix | 694.1911 | 11.3393 | 8.1116 | 694.9320 | 10.0000 |
| Stationary_kNN | S1_sev | 816.7019 | 20.8817 | 14.9379 | 814.1772 | 10.0000 |
| Stationary_kNN | S1_mod | 758.8562 | 22.3731 | 16.0048 | 760.3090 | 10.0000 |
| Stationary_kNN | S1_unseen | 759.0850 | 15.8719 | 11.3540 | 761.1012 | 10.0000 |
| Stationary_kNN | S2_seq | 831.2652 | 20.9392 | 14.9790 | 836.4973 | 10.0000 |
| Stationary_kNN | S3_global | 880.5794 | 29.6469 | 21.2081 | 880.7440 | 10.0000 |
| Stationary_kNN | Recovery | 785.2715 | 21.7749 | 15.5769 | 787.3850 | 10.0000 |
| Stationary_kNN | LT_S0 | 1280.9592 | 42.9386 | 30.7165 | 1265.9855 | 10.0000 |
| Stationary_kNN | LT_clean | 1533.9772 | 45.3428 | 32.4363 | 1522.4356 | 10.0000 |
| Stationary_kNN | LT_drift | 1289.6734 | 45.1660 | 32.3098 | 1272.6211 | 10.0000 |
| GlobalClock_kNN | S0 | 708.9190 | 18.6754 | 13.3596 | 710.1625 | 10.0000 |
| GlobalClock_kNN | S0_mix | 708.8950 | 13.1888 | 9.4347 | 708.6970 | 10.0000 |
| GlobalClock_kNN | S1_sev | 810.5407 | 18.1373 | 12.9747 | 803.7460 | 10.0000 |
| GlobalClock_kNN | S1_mod | 772.5038 | 20.0541 | 14.3459 | 769.9664 | 10.0000 |
| GlobalClock_kNN | S1_unseen | 750.9580 | 19.2042 | 13.7379 | 747.0000 | 10.0000 |
| GlobalClock_kNN | S2_seq | 817.0227 | 21.5970 | 15.4496 | 814.6874 | 10.0000 |
| GlobalClock_kNN | S3_global | 856.2752 | 17.3660 | 12.4229 | 856.1929 | 10.0000 |
| GlobalClock_kNN | Recovery | 792.5322 | 25.8045 | 18.4594 | 789.2162 | 10.0000 |
| GlobalClock_kNN | LT_S0 | 1292.2183 | 37.4998 | 26.8258 | 1295.5000 | 10.0000 |
| GlobalClock_kNN | LT_clean | 1506.0619 | 33.1247 | 23.6960 | 1495.0857 | 10.0000 |
| GlobalClock_kNN | LT_drift | 1300.4160 | 40.2550 | 28.7967 | 1308.6728 | 10.0000 |
| ModelClock_kNN_dev | S0 | 701.2692 | 19.0268 | 13.6110 | 695.4946 | 10.0000 |
| ModelClock_kNN_dev | S0_mix | 703.7655 | 9.7172 | 6.9513 | 704.8588 | 10.0000 |
| ModelClock_kNN_dev | S1_sev | 812.6337 | 15.8988 | 11.3733 | 811.5132 | 10.0000 |
| ModelClock_kNN_dev | S1_mod | 765.6327 | 20.8917 | 14.9450 | 758.4141 | 10.0000 |
| ModelClock_kNN_dev | S1_unseen | 756.6602 | 15.6762 | 11.2140 | 759.2756 | 10.0000 |
| ModelClock_kNN_dev | S2_seq | 813.9693 | 17.2879 | 12.3670 | 812.2929 | 10.0000 |
| ModelClock_kNN_dev | S3_global | 862.1373 | 23.2453 | 16.6287 | 859.8798 | 10.0000 |
| ModelClock_kNN_dev | Recovery | 790.4594 | 17.1732 | 12.2849 | 790.1665 | 10.0000 |
| ModelClock_kNN_dev | LT_S0 | 1285.1196 | 36.7994 | 26.3247 | 1276.4470 | 10.0000 |
| ModelClock_kNN_dev | LT_clean | 1507.0959 | 35.4203 | 25.3382 | 1500.3304 | 10.0000 |
| ModelClock_kNN_dev | LT_drift | 1291.9885 | 37.0668 | 26.5160 | 1291.5906 | 10.0000 |
| ModelClock_kNN_drift | S0 | 712.9654 | 13.0032 | 9.3019 | 709.0232 | 10.0000 |
| ModelClock_kNN_drift | S0_mix | 712.9157 | 14.2792 | 10.2147 | 706.9821 | 10.0000 |
| ModelClock_kNN_drift | S1_sev | 805.2736 | 23.3188 | 16.6813 | 805.2182 | 10.0000 |
| ModelClock_kNN_drift | S1_mod | 779.5679 | 14.7137 | 10.5256 | 775.7902 | 10.0000 |
| ModelClock_kNN_drift | S1_unseen | 756.4488 | 16.1516 | 11.5542 | 756.7051 | 10.0000 |
| ModelClock_kNN_drift | S2_seq | 805.4198 | 18.8078 | 13.4543 | 799.4705 | 10.0000 |
| ModelClock_kNN_drift | S3_global | 831.2522 | 17.0222 | 12.1770 | 836.2817 | 10.0000 |
| ModelClock_kNN_drift | Recovery | 790.9108 | 25.0088 | 17.8902 | 782.8263 | 10.0000 |
| ModelClock_kNN_drift | LT_S0 | 1311.2620 | 42.3694 | 30.3092 | 1314.7796 | 10.0000 |
| ModelClock_kNN_drift | LT_clean | 1487.0855 | 32.5113 | 23.2572 | 1486.4444 | 10.0000 |
| ModelClock_kNN_drift | LT_drift | 1308.0008 | 42.2395 | 30.2163 | 1304.5760 | 10.0000 |
| SlidingWindow_kNN | S0 | 713.3710 | 16.5825 | 11.8624 | 706.3130 | 10.0000 |
| SlidingWindow_kNN | S0_mix | 713.9890 | 14.0223 | 10.0310 | 712.2487 | 10.0000 |
| SlidingWindow_kNN | S1_sev | 815.1865 | 20.3623 | 14.5663 | 808.0660 | 10.0000 |
| SlidingWindow_kNN | S1_mod | 775.3750 | 20.6213 | 14.7516 | 771.4773 | 10.0000 |
| SlidingWindow_kNN | S1_unseen | 766.3069 | 18.2965 | 13.0885 | 768.8213 | 10.0000 |
| SlidingWindow_kNN | S2_seq | 823.7936 | 23.7170 | 16.9661 | 825.2791 | 10.0000 |
| SlidingWindow_kNN | S3_global | 870.5947 | 17.2689 | 12.3534 | 863.5588 | 10.0000 |
| SlidingWindow_kNN | Recovery | 801.8727 | 21.4224 | 15.3247 | 794.7434 | 10.0000 |
| SlidingWindow_kNN | LT_S0 | 1352.7622 | 35.3982 | 25.3224 | 1347.0653 | 10.0000 |
| SlidingWindow_kNN | LT_clean | 1554.4707 | 36.5820 | 26.1692 | 1566.6992 | 10.0000 |
| SlidingWindow_kNN | LT_drift | 1353.5301 | 29.7939 | 21.3133 | 1351.2619 | 10.0000 |
| LocalClock_kNN_dev | S0 | 710.4293 | 19.5898 | 14.0137 | 710.2383 | 10.0000 |
| LocalClock_kNN_dev | S0_mix | 707.3341 | 12.1544 | 8.6947 | 705.1327 | 10.0000 |
| LocalClock_kNN_dev | S1_sev | 821.8896 | 22.1961 | 15.8781 | 817.8421 | 10.0000 |
| LocalClock_kNN_dev | S1_mod | 768.7248 | 24.2686 | 17.3607 | 770.5577 | 10.0000 |
| LocalClock_kNN_dev | S1_unseen | 760.5432 | 18.2251 | 13.0374 | 764.1015 | 10.0000 |
| LocalClock_kNN_dev | S2_seq | 824.3963 | 25.5185 | 18.2548 | 820.2885 | 10.0000 |
| LocalClock_kNN_dev | S3_global | 880.2149 | 22.0867 | 15.7999 | 871.5649 | 10.0000 |
| LocalClock_kNN_dev | Recovery | 794.7675 | 25.3420 | 18.1286 | 795.0051 | 10.0000 |
| LocalClock_kNN_dev | LT_S0 | 1296.3868 | 34.0730 | 24.3744 | 1295.3248 | 10.0000 |
| LocalClock_kNN_dev | LT_clean | 1521.2235 | 37.7573 | 27.0100 | 1507.1065 | 10.0000 |
| LocalClock_kNN_dev | LT_drift | 1308.4905 | 39.8344 | 28.4958 | 1306.2386 | 10.0000 |
| LocalClock_kNN_drift | S0 | 723.6241 | 16.6595 | 11.9175 | 717.9755 | 10.0000 |
| LocalClock_kNN_drift | S0_mix | 713.1899 | 17.4912 | 12.5125 | 712.8119 | 10.0000 |
| LocalClock_kNN_drift | S1_sev | 808.6058 | 13.4784 | 9.6418 | 804.1520 | 10.0000 |
| LocalClock_kNN_drift | S1_mod | 783.0520 | 19.4487 | 13.9128 | 774.9383 | 10.0000 |
| LocalClock_kNN_drift | S1_unseen | 761.0540 | 20.8525 | 14.9170 | 758.5616 | 10.0000 |
| LocalClock_kNN_drift | S2_seq | 809.7251 | 13.0813 | 9.3578 | 806.8234 | 10.0000 |
| LocalClock_kNN_drift | S3_global | 850.8698 | 19.8825 | 14.2231 | 847.2043 | 10.0000 |
| LocalClock_kNN_drift | Recovery | 798.4233 | 19.0873 | 13.6543 | 799.5641 | 10.0000 |
| LocalClock_kNN_drift | LT_S0 | 1312.7526 | 30.8478 | 22.0672 | 1319.5315 | 10.0000 |
| LocalClock_kNN_drift | LT_clean | 1489.6734 | 30.4994 | 21.8180 | 1494.1150 | 10.0000 |
| LocalClock_kNN_drift | LT_drift | 1322.5034 | 30.9102 | 22.1118 | 1327.9315 | 10.0000 |
| GlobalTrig_GlobalDec_matched | S0 | 700.1234 | 16.4316 | 11.7545 | 696.3010 | 10.0000 |
| GlobalTrig_GlobalDec_matched | S0_mix | 694.7628 | 12.9470 | 9.2617 | 697.6535 | 10.0000 |
| GlobalTrig_GlobalDec_matched | S1_sev | 785.0030 | 19.7662 | 14.1399 | 782.9076 | 10.0000 |
| GlobalTrig_GlobalDec_matched | S1_mod | 760.9050 | 20.9027 | 14.9529 | 760.1090 | 10.0000 |
| GlobalTrig_GlobalDec_matched | S1_unseen | 737.0002 | 20.6412 | 14.7659 | 740.0712 | 10.0000 |
| GlobalTrig_GlobalDec_matched | S2_seq | 793.3705 | 23.0107 | 16.4609 | 786.4620 | 10.0000 |
| GlobalTrig_GlobalDec_matched | S3_global | 808.4377 | 19.0759 | 13.6461 | 803.2638 | 10.0000 |
| GlobalTrig_GlobalDec_matched | Recovery | 775.0899 | 24.5460 | 17.5591 | 781.1429 | 10.0000 |
| GlobalTrig_GlobalDec_matched | LT_S0 | 1279.7779 | 41.2099 | 29.4798 | 1267.5770 | 10.0000 |
| GlobalTrig_GlobalDec_matched | LT_clean | 1471.3876 | 36.9634 | 26.4420 | 1470.6738 | 10.0000 |
| GlobalTrig_GlobalDec_matched | LT_drift | 1290.0848 | 45.1527 | 32.3003 | 1278.1722 | 10.0000 |
| GlobalTrig_GlobalDec_dev | S0 | 700.6274 | 16.6751 | 11.9286 | 695.0562 | 10.0000 |
| GlobalTrig_GlobalDec_dev | S0_mix | 694.6672 | 10.3629 | 7.4131 | 694.4205 | 10.0000 |
| GlobalTrig_GlobalDec_dev | S1_sev | 784.4118 | 16.7099 | 11.9535 | 777.6752 | 10.0000 |
| GlobalTrig_GlobalDec_dev | S1_mod | 765.4192 | 21.2542 | 15.2043 | 760.6912 | 10.0000 |
| GlobalTrig_GlobalDec_dev | S1_unseen | 737.1156 | 18.2791 | 13.0761 | 737.2343 | 10.0000 |
| GlobalTrig_GlobalDec_dev | S2_seq | 789.0717 | 23.8279 | 17.0455 | 785.0431 | 10.0000 |
| GlobalTrig_GlobalDec_dev | S3_global | 798.6000 | 11.5494 | 8.2619 | 797.5399 | 10.0000 |
| GlobalTrig_GlobalDec_dev | Recovery | 775.3702 | 23.6599 | 16.9253 | 772.3086 | 10.0000 |
| GlobalTrig_GlobalDec_dev | LT_S0 | 1289.4464 | 46.1252 | 32.9960 | 1277.0918 | 10.0000 |
| GlobalTrig_GlobalDec_dev | LT_clean | 1465.1581 | 41.2205 | 29.4874 | 1457.9448 | 10.0000 |
| GlobalTrig_GlobalDec_dev | LT_drift | 1293.8642 | 47.4805 | 33.9655 | 1275.3756 | 10.0000 |
| LocalTrig_HardReset_kNN | S0 | 700.8973 | 15.1983 | 10.8722 | 696.9256 | 10.0000 |
| LocalTrig_HardReset_kNN | S0_mix | 694.0911 | 13.7096 | 9.8073 | 690.3978 | 10.0000 |
| LocalTrig_HardReset_kNN | S1_sev | 782.6327 | 23.8097 | 17.0324 | 777.5887 | 10.0000 |
| LocalTrig_HardReset_kNN | S1_mod | 761.9412 | 23.4638 | 16.7850 | 764.1593 | 10.0000 |
| LocalTrig_HardReset_kNN | S1_unseen | 733.9123 | 17.0810 | 12.2190 | 731.5913 | 10.0000 |
| LocalTrig_HardReset_kNN | S2_seq | 789.4114 | 19.6976 | 14.0908 | 785.6386 | 10.0000 |
| LocalTrig_HardReset_kNN | S3_global | 812.1180 | 19.3240 | 13.8235 | 815.7359 | 10.0000 |
| LocalTrig_HardReset_kNN | Recovery | 778.0997 | 21.4357 | 15.3342 | 774.6433 | 10.0000 |
| LocalTrig_HardReset_kNN | LT_S0 | 1289.2246 | 41.1684 | 29.4501 | 1281.6831 | 10.0000 |
| LocalTrig_HardReset_kNN | LT_clean | 1454.9019 | 41.2323 | 29.4958 | 1437.6783 | 10.0000 |
| LocalTrig_HardReset_kNN | LT_drift | 1293.9482 | 39.2197 | 28.0561 | 1279.3160 | 10.0000 |
| RL_Decay_kNN | S0 | 701.8870 | 16.1903 | 11.5819 | 698.2278 | 10.0000 |
| RL_Decay_kNN | S0_mix | 692.4235 | 12.3976 | 8.8687 | 691.6592 | 10.0000 |
| RL_Decay_kNN | S1_sev | 788.6152 | 21.4890 | 15.3723 | 787.4309 | 10.0000 |
| RL_Decay_kNN | S1_mod | 761.3403 | 22.8250 | 16.3280 | 764.7935 | 10.0000 |
| RL_Decay_kNN | S1_unseen | 740.3204 | 15.2482 | 10.9079 | 742.1776 | 10.0000 |
| RL_Decay_kNN | S2_seq | 792.7832 | 18.0471 | 12.9101 | 791.5870 | 10.0000 |
| RL_Decay_kNN | S3_global | 823.5483 | 19.7418 | 14.1224 | 822.3181 | 10.0000 |
| RL_Decay_kNN | Recovery | 779.9367 | 24.9766 | 17.8672 | 776.8760 | 10.0000 |
| RL_Decay_kNN | LT_S0 | 1279.3309 | 39.4305 | 28.2069 | 1267.3376 | 10.0000 |
| RL_Decay_kNN | LT_clean | 1465.9564 | 48.8863 | 34.9712 | 1459.1027 | 10.0000 |
| RL_Decay_kNN | LT_drift | 1288.3833 | 42.0599 | 30.0879 | 1276.4253 | 10.0000 |
| DiscountedLinUCB_Fixed | S0 | 716.0944 | 18.6198 | 13.3198 | 721.6978 | 10.0000 |
| DiscountedLinUCB_Fixed | S0_mix | 726.5168 | 24.3023 | 17.3848 | 721.7251 | 10.0000 |
| DiscountedLinUCB_Fixed | S1_sev | 805.0188 | 21.6532 | 15.4898 | 807.5277 | 10.0000 |
| DiscountedLinUCB_Fixed | S1_mod | 774.3070 | 22.9090 | 16.3881 | 773.3694 | 10.0000 |
| DiscountedLinUCB_Fixed | S1_unseen | 753.0562 | 18.3901 | 13.1555 | 756.4326 | 10.0000 |
| DiscountedLinUCB_Fixed | S2_seq | 803.9989 | 24.0500 | 17.2043 | 803.8752 | 10.0000 |
| DiscountedLinUCB_Fixed | S3_global | 811.6578 | 27.0028 | 19.3167 | 809.7683 | 10.0000 |
| DiscountedLinUCB_Fixed | Recovery | 787.4294 | 25.8975 | 18.5259 | 791.7855 | 10.0000 |
| DiscountedLinUCB_Fixed | LT_S0 | 1328.6114 | 33.4827 | 23.9521 | 1324.6035 | 10.0000 |
| DiscountedLinUCB_Fixed | LT_clean | 1521.6450 | 39.9310 | 28.5649 | 1529.9923 | 10.0000 |
| DiscountedLinUCB_Fixed | LT_drift | 1329.2036 | 35.2915 | 25.2460 | 1310.1204 | 10.0000 |
| ParetoBanditStyle | S0 | 732.2961 | 24.3095 | 17.3900 | 728.0066 | 10.0000 |
| ParetoBanditStyle | S0_mix | 744.4567 | 15.3072 | 10.9501 | 740.5891 | 10.0000 |
| ParetoBanditStyle | S1_sev | 833.3443 | 16.9287 | 12.1100 | 828.7212 | 10.0000 |
| ParetoBanditStyle | S1_mod | 790.9601 | 26.3438 | 18.8452 | 787.6292 | 10.0000 |
| ParetoBanditStyle | S1_unseen | 778.9686 | 24.7244 | 17.6868 | 776.1314 | 10.0000 |
| ParetoBanditStyle | S2_seq | 839.9593 | 19.9764 | 14.2903 | 839.5494 | 10.0000 |
| ParetoBanditStyle | S3_global | 886.4912 | 20.8831 | 14.9388 | 884.6259 | 10.0000 |
| ParetoBanditStyle | Recovery | 815.9318 | 16.9436 | 12.1207 | 811.7877 | 10.0000 |
| ParetoBanditStyle | LT_S0 | 1345.4657 | 35.0908 | 25.1025 | 1345.8639 | 10.0000 |
| ParetoBanditStyle | LT_clean | 1550.0337 | 33.3447 | 23.8534 | 1559.6215 | 10.0000 |
| ParetoBanditStyle | LT_drift | 1350.2977 | 25.0575 | 17.9251 | 1343.8316 | 10.0000 |
| dLinUCB_MultiSlave | S0 | 738.5320 | 40.0774 | 28.6696 | 734.0321 | 10.0000 |
| dLinUCB_MultiSlave | S0_mix | 746.5235 | 32.7784 | 23.4482 | 738.0101 | 10.0000 |
| dLinUCB_MultiSlave | S1_sev | 821.7142 | 23.7136 | 16.9637 | 819.8256 | 10.0000 |
| dLinUCB_MultiSlave | S1_mod | 829.2290 | 37.5703 | 26.8762 | 828.0607 | 10.0000 |
| dLinUCB_MultiSlave | S1_unseen | 810.8925 | 60.7886 | 43.4855 | 792.6339 | 10.0000 |
| dLinUCB_MultiSlave | S2_seq | 841.2576 | 41.9073 | 29.9786 | 836.5561 | 10.0000 |
| dLinUCB_MultiSlave | S3_global | 823.9281 | 35.0216 | 25.0529 | 809.5848 | 10.0000 |
| dLinUCB_MultiSlave | Recovery | 824.4607 | 38.9547 | 27.8665 | 814.5680 | 10.0000 |
| dLinUCB_MultiSlave | LT_S0 | 1556.6047 | 150.6975 | 107.8025 | 1583.3747 | 10.0000 |
| dLinUCB_MultiSlave | LT_clean | 1633.7170 | 66.4559 | 47.5397 | 1647.9766 | 10.0000 |
| dLinUCB_MultiSlave | LT_drift | 1570.7660 | 105.0936 | 75.1795 | 1551.7591 | 10.0000 |

### 每 seed 等权宏平均

先在同一 seed 内对规定流等权平均，再在 seed 间计算统计量；不把各流标准误当作独立样本合并。

| 方法 | 宏集合 | mean | std | CI95 half | median | n |
| --- | --- | --- | --- | --- | --- | --- |
| BestFixed | Group_A | 919.7909 | 28.7467 | 20.5641 | 918.1143 | 10.0000 |
| BestFixed | Group_B | 1525.3078 | 43.1511 | 30.8684 | 1513.8954 | 10.0000 |
| BestFixed | localized_drift | 1036.8764 | 40.6760 | 29.0979 | 1051.5605 | 10.0000 |
| Cheapest | Group_A | 1531.7335 | 13.4088 | 9.5921 | 1531.8020 | 10.0000 |
| Cheapest | Group_B | 2884.2979 | 30.7511 | 21.9980 | 2886.4551 | 10.0000 |
| Cheapest | localized_drift | 1799.7335 | 14.0079 | 10.0207 | 1795.0668 | 10.0000 |
| Stationary_kNN | Group_A | 778.4602 | 15.3081 | 10.9508 | 773.8454 | 10.0000 |
| Stationary_kNN | Group_B | 1368.2033 | 42.5095 | 30.4095 | 1355.2013 | 10.0000 |
| Stationary_kNN | localized_drift | 939.9771 | 15.6794 | 11.2164 | 941.7838 | 10.0000 |
| GlobalClock_kNN | Group_A | 777.2058 | 16.0245 | 11.4632 | 773.9278 | 10.0000 |
| GlobalClock_kNN | Group_B | 1366.2321 | 34.3621 | 24.5811 | 1361.0206 | 10.0000 |
| GlobalClock_kNN | localized_drift | 931.4174 | 11.6208 | 8.3130 | 926.9231 | 10.0000 |
| ModelClock_kNN_dev | Group_A | 775.8159 | 13.1183 | 9.3843 | 772.2581 | 10.0000 |
| ModelClock_kNN_dev | Group_B | 1361.4013 | 35.4104 | 25.3311 | 1352.0130 | 10.0000 |
| ModelClock_kNN_dev | localized_drift | 931.1984 | 11.9340 | 8.5371 | 929.7976 | 10.0000 |
| ModelClock_kNN_drift | Group_A | 774.3443 | 13.4315 | 9.6083 | 771.4071 | 10.0000 |
| ModelClock_kNN_drift | Group_B | 1368.7828 | 35.7400 | 25.5668 | 1360.2035 | 10.0000 |
| ModelClock_kNN_drift | localized_drift | 926.7591 | 9.9605 | 7.1253 | 926.3591 | 10.0000 |
| SlidingWindow_kNN | Group_A | 785.0612 | 13.2745 | 9.4960 | 779.3867 | 10.0000 |
| SlidingWindow_kNN | Group_B | 1420.2543 | 31.7539 | 22.7154 | 1417.6338 | 10.0000 |
| SlidingWindow_kNN | localized_drift | 947.0265 | 13.5405 | 9.6863 | 942.9581 | 10.0000 |
| LocalClock_kNN_dev | Group_A | 783.5375 | 17.9512 | 12.8415 | 782.4615 | 10.0000 |
| LocalClock_kNN_dev | Group_B | 1375.3669 | 35.4032 | 25.3259 | 1369.1660 | 10.0000 |
| LocalClock_kNN_dev | localized_drift | 939.3555 | 18.0006 | 12.8769 | 939.0540 | 10.0000 |
| LocalClock_kNN_drift | Group_A | 781.0680 | 14.1664 | 10.1341 | 775.7467 | 10.0000 |
| LocalClock_kNN_drift | Group_B | 1374.9765 | 28.5521 | 20.4250 | 1380.7609 | 10.0000 |
| LocalClock_kNN_drift | localized_drift | 930.4221 | 10.8748 | 7.7793 | 928.0805 | 10.0000 |
| GlobalTrig_GlobalDec_matched | Group_A | 756.8366 | 15.8955 | 11.3709 | 749.0908 | 10.0000 |
| GlobalTrig_GlobalDec_matched | Group_B | 1347.0834 | 39.2929 | 28.1084 | 1336.8379 | 10.0000 |
| GlobalTrig_GlobalDec_matched | localized_drift | 909.5333 | 14.4828 | 10.3604 | 905.0282 | 10.0000 |
| GlobalTrig_GlobalDec_dev | Group_A | 755.6604 | 14.3395 | 10.2579 | 747.4582 | 10.0000 |
| GlobalTrig_GlobalDec_dev | Group_B | 1349.4896 | 42.1836 | 30.1763 | 1338.1945 | 10.0000 |
| GlobalTrig_GlobalDec_dev | localized_drift | 908.2353 | 12.4979 | 8.9404 | 906.3863 | 10.0000 |
| LocalTrig_HardReset_kNN | Group_A | 756.6380 | 15.4232 | 11.0331 | 754.1393 | 10.0000 |
| LocalTrig_HardReset_kNN | Group_B | 1346.0249 | 39.3692 | 28.1630 | 1332.8519 | 10.0000 |
| LocalTrig_HardReset_kNN | localized_drift | 904.5599 | 14.5119 | 10.3812 | 903.2025 | 10.0000 |
| RL_Decay_kNN | Group_A | 760.1068 | 15.8581 | 11.3442 | 756.9678 | 10.0000 |
| RL_Decay_kNN | Group_B | 1344.5569 | 41.4519 | 29.6529 | 1332.6046 | 10.0000 |
| RL_Decay_kNN | localized_drift | 909.8031 | 14.3271 | 10.2490 | 912.6730 | 10.0000 |
| DiscountedLinUCB_Fixed | Group_A | 772.2599 | 18.1865 | 13.0099 | 778.5935 | 10.0000 |
| DiscountedLinUCB_Fixed | Group_B | 1393.1533 | 31.8793 | 22.8051 | 1387.9494 | 10.0000 |
| DiscountedLinUCB_Fixed | localized_drift | 931.6052 | 11.8331 | 8.4649 | 932.0897 | 10.0000 |
| ParetoBanditStyle | Group_A | 802.8010 | 18.0410 | 12.9058 | 799.4019 | 10.0000 |
| ParetoBanditStyle | Group_B | 1415.2657 | 27.4462 | 19.6338 | 1417.1075 | 10.0000 |
| ParetoBanditStyle | localized_drift | 958.6532 | 13.4429 | 9.6164 | 955.2201 | 10.0000 |
| dLinUCB_MultiSlave | Group_A | 804.5672 | 25.2913 | 18.0923 | 802.6629 | 10.0000 |
| dLinUCB_MultiSlave | Group_B | 1587.0292 | 93.6884 | 67.0206 | 1583.3399 | 10.0000 |
| dLinUCB_MultiSlave | localized_drift | 987.3621 | 23.3569 | 16.7085 | 983.4628 | 10.0000 |

## 表 2 — Gap 分解与 anchor 配对反事实

| 方法 | 场景 | 指标 | mean ± CI95 |
| --- | --- | --- | --- |
| BestFixed | S1_sev | pre_drift_cum_gap | 215.0784 ± 14.5684 (n=10) |
| BestFixed | S1_sev | post_drift_cum_gap | 714.1086 ± 33.4299 (n=10) |
| BestFixed | S1_sev | active_drift_cum_gap | 314.6658 ± 38.5634 (n=10) |
| BestFixed | S1_sev | clean_post_cum_gap | 399.4427 ± 10.2139 (n=10) |
| BestFixed | S1_sev | delta_cf_total | 213.8365 ± 55.4703 (n=10) |
| BestFixed | S1_sev | delta_cf_active_drift | 213.8365 ± 55.4703 (n=10) |
| BestFixed | S1_sev | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S1_sev | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S1_unseen | pre_drift_cum_gap | 215.0784 ± 14.5684 (n=10) |
| BestFixed | S1_unseen | post_drift_cum_gap | 500.2721 ± 24.6639 (n=10) |
| BestFixed | S1_unseen | active_drift_cum_gap | 148.6807 ± 5.4343 (n=10) |
| BestFixed | S1_unseen | clean_post_cum_gap | 351.5913 ± 22.0396 (n=10) |
| BestFixed | S1_unseen | delta_cf_total | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S1_unseen | delta_cf_active_drift | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S1_unseen | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S1_unseen | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S2_seq | pre_drift_cum_gap | 215.0784 ± 14.5684 (n=10) |
| BestFixed | S2_seq | post_drift_cum_gap | 728.7300 ± 13.8398 (n=10) |
| BestFixed | S2_seq | active_drift_cum_gap | 375.5353 ± 16.9273 (n=10) |
| BestFixed | S2_seq | clean_post_cum_gap | 353.1948 ± 11.2789 (n=10) |
| BestFixed | S2_seq | delta_cf_total | 228.4580 ± 31.3669 (n=10) |
| BestFixed | S2_seq | delta_cf_active_drift | 228.4579 ± 31.3669 (n=10) |
| BestFixed | S2_seq | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S2_seq | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S3_global | pre_drift_cum_gap | 215.0784 ± 14.5684 (n=10) |
| BestFixed | S3_global | post_drift_cum_gap | 1510.3920 ± 234.9537 (n=10) |
| BestFixed | S3_global | active_drift_cum_gap | 1510.3920 ± 234.9537 (n=10) |
| BestFixed | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S3_global | delta_cf_total | 1010.1200 ± 257.8077 (n=10) |
| BestFixed | S3_global | delta_cf_active_drift | 1010.1200 ± 257.8077 (n=10) |
| BestFixed | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| BestFixed | Recovery | pre_drift_cum_gap | 215.0784 ± 14.5684 (n=10) |
| BestFixed | Recovery | post_drift_cum_gap | 607.7046 ± 10.1755 (n=10) |
| BestFixed | Recovery | active_drift_cum_gap | 155.7259 ± 20.1614 (n=10) |
| BestFixed | Recovery | clean_post_cum_gap | 399.4427 ± 10.2139 (n=10) |
| BestFixed | Recovery | delta_cf_total | 107.4325 ± 28.6675 (n=10) |
| BestFixed | Recovery | delta_cf_active_drift | 107.4325 ± 28.6675 (n=10) |
| BestFixed | Recovery | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | Recovery | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | Recovery | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| BestFixed | Recovery | post_recovery_cum_gap | 52.5360 ± 9.5920 (n=10) |
| BestFixed | LT_clean | pre_drift_cum_gap | 413.8908 ± 22.8257 (n=10) |
| BestFixed | LT_clean | post_drift_cum_gap | 1391.1187 ± 160.0590 (n=10) |
| BestFixed | LT_clean | active_drift_cum_gap | 698.0120 ± 157.9277 (n=10) |
| BestFixed | LT_clean | clean_post_cum_gap | 693.1067 ± 19.5165 (n=10) |
| BestFixed | LT_clean | delta_cf_total | 422.4477 ± 219.0407 (n=10) |
| BestFixed | LT_clean | delta_cf_active_drift | 422.4477 ± 219.0407 (n=10) |
| BestFixed | LT_clean | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | LT_clean | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| BestFixed | LT_clean | rare_clean_mean_gap | 0.3081 ± 0.0201 (n=10) |
| BestFixed | LT_drift | pre_drift_cum_gap | 413.8908 ± 22.8257 (n=10) |
| BestFixed | LT_drift | post_drift_cum_gap | 974.4612 ± 75.9433 (n=10) |
| BestFixed | LT_drift | active_drift_cum_gap | 64.6115 ± 11.2308 (n=10) |
| BestFixed | LT_drift | clean_post_cum_gap | 909.8497 ± 73.0669 (n=10) |
| BestFixed | LT_drift | delta_cf_total | 5.7901 ± 16.1636 (n=10) |
| BestFixed | LT_drift | delta_cf_active_drift | 5.7901 ± 16.1636 (n=10) |
| BestFixed | LT_drift | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | LT_drift | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| BestFixed | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| BestFixed | LT_drift | rare_clean_mean_gap | 0.2910 ± 0.0149 (n=10) |
| Cheapest | S1_sev | pre_drift_cum_gap | 458.4656 ± 8.6725 (n=10) |
| Cheapest | S1_sev | post_drift_cum_gap | 1069.9078 ± 6.5670 (n=10) |
| Cheapest | S1_sev | active_drift_cum_gap | 269.1885 ± 6.2606 (n=10) |
| Cheapest | S1_sev | clean_post_cum_gap | 800.7193 ± 7.5419 (n=10) |
| Cheapest | S1_sev | delta_cf_total | -8.4635 ± 1.2397 (n=10) |
| Cheapest | S1_sev | delta_cf_active_drift | -8.4635 ± 1.2397 (n=10) |
| Cheapest | S1_sev | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S1_sev | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S1_unseen | pre_drift_cum_gap | 458.4656 ± 8.6725 (n=10) |
| Cheapest | S1_unseen | post_drift_cum_gap | 1078.3713 ± 6.2847 (n=10) |
| Cheapest | S1_unseen | active_drift_cum_gap | 177.6406 ± 5.6945 (n=10) |
| Cheapest | S1_unseen | clean_post_cum_gap | 900.7306 ± 6.8396 (n=10) |
| Cheapest | S1_unseen | delta_cf_total | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S1_unseen | delta_cf_active_drift | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S1_unseen | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S1_unseen | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S2_seq | pre_drift_cum_gap | 458.4656 ± 8.6725 (n=10) |
| Cheapest | S2_seq | post_drift_cum_gap | 1068.4792 ± 6.4394 (n=10) |
| Cheapest | S2_seq | active_drift_cum_gap | 335.4781 ± 7.2878 (n=10) |
| Cheapest | S2_seq | clean_post_cum_gap | 733.0011 ± 7.7836 (n=10) |
| Cheapest | S2_seq | delta_cf_total | -9.8921 ± 1.1558 (n=10) |
| Cheapest | S2_seq | delta_cf_active_drift | -9.8920 ± 1.1558 (n=10) |
| Cheapest | S2_seq | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S2_seq | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S3_global | pre_drift_cum_gap | 458.4656 ± 8.6725 (n=10) |
| Cheapest | S3_global | post_drift_cum_gap | 1063.6913 ± 6.3339 (n=10) |
| Cheapest | S3_global | active_drift_cum_gap | 1063.6913 ± 6.3339 (n=10) |
| Cheapest | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S3_global | delta_cf_total | -14.6800 ± 1.6281 (n=10) |
| Cheapest | S3_global | delta_cf_active_drift | -14.6800 ± 1.6281 (n=10) |
| Cheapest | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Cheapest | Recovery | pre_drift_cum_gap | 458.4656 ± 8.6725 (n=10) |
| Cheapest | Recovery | post_drift_cum_gap | 1073.2038 ± 7.0000 (n=10) |
| Cheapest | Recovery | active_drift_cum_gap | 132.6131 ± 6.3012 (n=10) |
| Cheapest | Recovery | clean_post_cum_gap | 800.7193 ± 7.5419 (n=10) |
| Cheapest | Recovery | delta_cf_total | -5.1675 ± 1.3502 (n=10) |
| Cheapest | Recovery | delta_cf_active_drift | -5.1675 ± 1.3502 (n=10) |
| Cheapest | Recovery | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | Recovery | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | Recovery | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Cheapest | Recovery | post_recovery_cum_gap | 139.8715 ± 3.6488 (n=10) |
| Cheapest | LT_clean | pre_drift_cum_gap | 863.9913 ± 13.8852 (n=10) |
| Cheapest | LT_clean | post_drift_cum_gap | 2008.3083 ± 23.8161 (n=10) |
| Cheapest | LT_clean | active_drift_cum_gap | 674.9866 ± 9.7066 (n=10) |
| Cheapest | LT_clean | clean_post_cum_gap | 1333.3217 ± 16.7629 (n=10) |
| Cheapest | LT_clean | delta_cf_total | -20.3523 ± 2.1282 (n=10) |
| Cheapest | LT_clean | delta_cf_active_drift | -20.3523 ± 2.1282 (n=10) |
| Cheapest | LT_clean | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | LT_clean | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Cheapest | LT_clean | rare_clean_mean_gap | 0.4813 ± 0.0156 (n=10) |
| Cheapest | LT_drift | pre_drift_cum_gap | 863.9913 ± 13.8852 (n=10) |
| Cheapest | LT_drift | post_drift_cum_gap | 2023.9508 ± 22.2558 (n=10) |
| Cheapest | LT_drift | active_drift_cum_gap | 59.2855 ± 2.2671 (n=10) |
| Cheapest | LT_drift | clean_post_cum_gap | 1964.6652 ± 22.0708 (n=10) |
| Cheapest | LT_drift | delta_cf_total | -4.7099 ± 1.1056 (n=10) |
| Cheapest | LT_drift | delta_cf_active_drift | -4.7099 ± 1.1056 (n=10) |
| Cheapest | LT_drift | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | LT_drift | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| Cheapest | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Cheapest | LT_drift | rare_clean_mean_gap | 0.5252 ± 0.0208 (n=10) |
| Stationary_kNN | S1_sev | pre_drift_cum_gap | 207.5489 ± 8.2775 (n=10) |
| Stationary_kNN | S1_sev | post_drift_cum_gap | 609.1530 ± 12.5074 (n=10) |
| Stationary_kNN | S1_sev | active_drift_cum_gap | 213.0781 ± 7.6376 (n=10) |
| Stationary_kNN | S1_sev | clean_post_cum_gap | 396.0749 ± 8.8735 (n=10) |
| Stationary_kNN | S1_sev | delta_cf_total | 114.9707 ± 12.6005 (n=10) |
| Stationary_kNN | S1_sev | delta_cf_active_drift | 114.6148 ± 11.5516 (n=10) |
| Stationary_kNN | S1_sev | delta_cf_clean_post | 0.3559 ± 1.6142 (n=10) |
| Stationary_kNN | S1_sev | delta_cf_never_drifted_post | 0.3559 ± 1.6142 (n=10) |
| Stationary_kNN | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Stationary_kNN | S1_unseen | pre_drift_cum_gap | 207.5489 ± 8.2775 (n=10) |
| Stationary_kNN | S1_unseen | post_drift_cum_gap | 551.5361 ± 8.8358 (n=10) |
| Stationary_kNN | S1_unseen | active_drift_cum_gap | 198.6639 ± 6.1995 (n=10) |
| Stationary_kNN | S1_unseen | clean_post_cum_gap | 352.8723 ± 7.4184 (n=10) |
| Stationary_kNN | S1_unseen | delta_cf_total | 57.3538 ± 7.6909 (n=10) |
| Stationary_kNN | S1_unseen | delta_cf_active_drift | 57.1404 ± 7.6444 (n=10) |
| Stationary_kNN | S1_unseen | delta_cf_clean_post | 0.2134 ± 1.5136 (n=10) |
| Stationary_kNN | S1_unseen | delta_cf_never_drifted_post | 0.2134 ± 1.5136 (n=10) |
| Stationary_kNN | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Stationary_kNN | S2_seq | pre_drift_cum_gap | 207.5489 ± 8.2775 (n=10) |
| Stationary_kNN | S2_seq | post_drift_cum_gap | 623.7163 ± 12.3932 (n=10) |
| Stationary_kNN | S2_seq | active_drift_cum_gap | 265.5132 ± 6.9940 (n=10) |
| Stationary_kNN | S2_seq | clean_post_cum_gap | 358.2032 ± 9.5717 (n=10) |
| Stationary_kNN | S2_seq | delta_cf_total | 129.5340 ± 13.4414 (n=10) |
| Stationary_kNN | S2_seq | delta_cf_active_drift | 128.6591 ± 11.9920 (n=10) |
| Stationary_kNN | S2_seq | delta_cf_clean_post | 0.8749 ± 2.4573 (n=10) |
| Stationary_kNN | S2_seq | delta_cf_never_drifted_post | 0.8749 ± 2.4573 (n=10) |
| Stationary_kNN | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Stationary_kNN | S3_global | pre_drift_cum_gap | 207.5489 ± 8.2775 (n=10) |
| Stationary_kNN | S3_global | post_drift_cum_gap | 673.0305 ± 21.2687 (n=10) |
| Stationary_kNN | S3_global | active_drift_cum_gap | 673.0305 ± 21.2687 (n=10) |
| Stationary_kNN | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| Stationary_kNN | S3_global | delta_cf_total | 178.8482 ± 23.2044 (n=10) |
| Stationary_kNN | S3_global | delta_cf_active_drift | 178.8482 ± 23.2044 (n=10) |
| Stationary_kNN | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| Stationary_kNN | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| Stationary_kNN | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Stationary_kNN | Recovery | pre_drift_cum_gap | 207.5489 ± 8.2775 (n=10) |
| Stationary_kNN | Recovery | post_drift_cum_gap | 577.7226 ± 10.7670 (n=10) |
| Stationary_kNN | Recovery | active_drift_cum_gap | 114.2892 ± 4.5511 (n=10) |
| Stationary_kNN | Recovery | clean_post_cum_gap | 395.8570 ± 8.6725 (n=10) |
| Stationary_kNN | Recovery | delta_cf_total | 83.5403 ± 8.8696 (n=10) |
| Stationary_kNN | Recovery | delta_cf_active_drift | 68.7663 ± 7.4111 (n=10) |
| Stationary_kNN | Recovery | delta_cf_clean_post | 0.1380 ± 1.4936 (n=10) |
| Stationary_kNN | Recovery | delta_cf_never_drifted_post | 0.1380 ± 1.4936 (n=10) |
| Stationary_kNN | Recovery | delta_cf_post_recovery | 14.6359 ± 4.1057 (n=10) |
| Stationary_kNN | Recovery | post_recovery_cum_gap | 67.5764 ± 4.9925 (n=10) |
| Stationary_kNN | LT_clean | pre_drift_cum_gap | 386.7502 ± 10.3487 (n=10) |
| Stationary_kNN | LT_clean | post_drift_cum_gap | 1147.2270 ± 26.0500 (n=10) |
| Stationary_kNN | LT_clean | active_drift_cum_gap | 495.5505 ± 17.2299 (n=10) |
| Stationary_kNN | LT_clean | clean_post_cum_gap | 651.6765 ± 17.9982 (n=10) |
| Stationary_kNN | LT_clean | delta_cf_total | 253.0180 ± 19.2020 (n=10) |
| Stationary_kNN | LT_clean | delta_cf_active_drift | 251.9102 ± 19.7575 (n=10) |
| Stationary_kNN | LT_clean | delta_cf_clean_post | 1.1078 ± 4.8366 (n=10) |
| Stationary_kNN | LT_clean | delta_cf_never_drifted_post | 1.1078 ± 4.8366 (n=10) |
| Stationary_kNN | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Stationary_kNN | LT_clean | rare_clean_mean_gap | 0.2490 ± 0.0114 (n=10) |
| Stationary_kNN | LT_drift | pre_drift_cum_gap | 386.7502 ± 10.3487 (n=10) |
| Stationary_kNN | LT_drift | post_drift_cum_gap | 902.9232 ± 24.7825 (n=10) |
| Stationary_kNN | LT_drift | active_drift_cum_gap | 52.3988 ± 4.9500 (n=10) |
| Stationary_kNN | LT_drift | clean_post_cum_gap | 850.5244 ± 25.6671 (n=10) |
| Stationary_kNN | LT_drift | delta_cf_total | 8.7143 ± 4.5764 (n=10) |
| Stationary_kNN | LT_drift | delta_cf_active_drift | 9.1903 ± 4.3168 (n=10) |
| Stationary_kNN | LT_drift | delta_cf_clean_post | -0.4760 ± 2.1562 (n=10) |
| Stationary_kNN | LT_drift | delta_cf_never_drifted_post | -0.4760 ± 2.1562 (n=10) |
| Stationary_kNN | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| Stationary_kNN | LT_drift | rare_clean_mean_gap | 0.2412 ± 0.0138 (n=10) |
| GlobalClock_kNN | S1_sev | pre_drift_cum_gap | 208.1219 ± 9.1555 (n=10) |
| GlobalClock_kNN | S1_sev | post_drift_cum_gap | 602.4187 ± 8.5254 (n=10) |
| GlobalClock_kNN | S1_sev | active_drift_cum_gap | 196.9686 ± 5.3105 (n=10) |
| GlobalClock_kNN | S1_sev | clean_post_cum_gap | 405.4501 ± 6.8483 (n=10) |
| GlobalClock_kNN | S1_sev | delta_cf_total | 101.6217 ± 10.9396 (n=10) |
| GlobalClock_kNN | S1_sev | delta_cf_active_drift | 98.1811 ± 9.5475 (n=10) |
| GlobalClock_kNN | S1_sev | delta_cf_clean_post | 3.4405 ± 2.9302 (n=10) |
| GlobalClock_kNN | S1_sev | delta_cf_never_drifted_post | 3.4405 ± 2.9302 (n=10) |
| GlobalClock_kNN | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalClock_kNN | S1_unseen | pre_drift_cum_gap | 208.1219 ± 9.1555 (n=10) |
| GlobalClock_kNN | S1_unseen | post_drift_cum_gap | 542.8361 ± 10.3393 (n=10) |
| GlobalClock_kNN | S1_unseen | active_drift_cum_gap | 186.3708 ± 6.8446 (n=10) |
| GlobalClock_kNN | S1_unseen | clean_post_cum_gap | 356.4653 ± 10.1302 (n=10) |
| GlobalClock_kNN | S1_unseen | delta_cf_total | 42.0390 ± 7.1897 (n=10) |
| GlobalClock_kNN | S1_unseen | delta_cf_active_drift | 42.7413 ± 6.8050 (n=10) |
| GlobalClock_kNN | S1_unseen | delta_cf_clean_post | -0.7023 ± 1.8927 (n=10) |
| GlobalClock_kNN | S1_unseen | delta_cf_never_drifted_post | -0.7023 ± 1.8927 (n=10) |
| GlobalClock_kNN | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalClock_kNN | S2_seq | pre_drift_cum_gap | 208.1219 ± 9.1555 (n=10) |
| GlobalClock_kNN | S2_seq | post_drift_cum_gap | 608.9008 ± 9.8689 (n=10) |
| GlobalClock_kNN | S2_seq | active_drift_cum_gap | 242.9622 ± 9.0303 (n=10) |
| GlobalClock_kNN | S2_seq | clean_post_cum_gap | 365.9386 ± 8.9753 (n=10) |
| GlobalClock_kNN | S2_seq | delta_cf_total | 108.1037 ± 11.3429 (n=10) |
| GlobalClock_kNN | S2_seq | delta_cf_active_drift | 104.4715 ± 10.8204 (n=10) |
| GlobalClock_kNN | S2_seq | delta_cf_clean_post | 3.6322 ± 4.4039 (n=10) |
| GlobalClock_kNN | S2_seq | delta_cf_never_drifted_post | 3.6322 ± 4.4039 (n=10) |
| GlobalClock_kNN | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalClock_kNN | S3_global | pre_drift_cum_gap | 208.1219 ± 9.1555 (n=10) |
| GlobalClock_kNN | S3_global | post_drift_cum_gap | 648.1533 ± 11.1717 (n=10) |
| GlobalClock_kNN | S3_global | active_drift_cum_gap | 648.1533 ± 11.1717 (n=10) |
| GlobalClock_kNN | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| GlobalClock_kNN | S3_global | delta_cf_total | 147.3562 ± 15.7999 (n=10) |
| GlobalClock_kNN | S3_global | delta_cf_active_drift | 147.3562 ± 15.7999 (n=10) |
| GlobalClock_kNN | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| GlobalClock_kNN | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| GlobalClock_kNN | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalClock_kNN | Recovery | pre_drift_cum_gap | 208.1219 ± 9.1555 (n=10) |
| GlobalClock_kNN | Recovery | post_drift_cum_gap | 584.4103 ± 12.2530 (n=10) |
| GlobalClock_kNN | Recovery | active_drift_cum_gap | 108.6894 ± 3.7322 (n=10) |
| GlobalClock_kNN | Recovery | clean_post_cum_gap | 404.0515 ± 7.2484 (n=10) |
| GlobalClock_kNN | Recovery | delta_cf_total | 83.6132 ± 10.6526 (n=10) |
| GlobalClock_kNN | Recovery | delta_cf_active_drift | 62.1244 ± 5.7171 (n=10) |
| GlobalClock_kNN | Recovery | delta_cf_clean_post | 2.0420 ± 3.5081 (n=10) |
| GlobalClock_kNN | Recovery | delta_cf_never_drifted_post | 2.0420 ± 3.5081 (n=10) |
| GlobalClock_kNN | Recovery | delta_cf_post_recovery | 19.4468 ± 4.2893 (n=10) |
| GlobalClock_kNN | Recovery | post_recovery_cum_gap | 71.6693 ± 5.5087 (n=10) |
| GlobalClock_kNN | LT_clean | pre_drift_cum_gap | 388.6202 ± 9.5606 (n=10) |
| GlobalClock_kNN | LT_clean | post_drift_cum_gap | 1117.4417 ± 17.9549 (n=10) |
| GlobalClock_kNN | LT_clean | active_drift_cum_gap | 460.2688 ± 12.7208 (n=10) |
| GlobalClock_kNN | LT_clean | clean_post_cum_gap | 657.1729 ± 13.4098 (n=10) |
| GlobalClock_kNN | LT_clean | delta_cf_total | 213.8436 ± 17.9182 (n=10) |
| GlobalClock_kNN | LT_clean | delta_cf_active_drift | 211.3553 ± 17.7992 (n=10) |
| GlobalClock_kNN | LT_clean | delta_cf_clean_post | 2.4884 ± 4.6205 (n=10) |
| GlobalClock_kNN | LT_clean | delta_cf_never_drifted_post | 2.4884 ± 4.6205 (n=10) |
| GlobalClock_kNN | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalClock_kNN | LT_clean | rare_clean_mean_gap | 0.2588 ± 0.0104 (n=10) |
| GlobalClock_kNN | LT_drift | pre_drift_cum_gap | 388.6202 ± 9.5606 (n=10) |
| GlobalClock_kNN | LT_drift | post_drift_cum_gap | 911.7958 ± 23.3910 (n=10) |
| GlobalClock_kNN | LT_drift | active_drift_cum_gap | 53.3059 ± 2.9333 (n=10) |
| GlobalClock_kNN | LT_drift | clean_post_cum_gap | 858.4900 ± 23.3358 (n=10) |
| GlobalClock_kNN | LT_drift | delta_cf_total | 8.1977 ± 10.2644 (n=10) |
| GlobalClock_kNN | LT_drift | delta_cf_active_drift | 7.7751 ± 3.2810 (n=10) |
| GlobalClock_kNN | LT_drift | delta_cf_clean_post | 0.4227 ± 7.6106 (n=10) |
| GlobalClock_kNN | LT_drift | delta_cf_never_drifted_post | 0.4227 ± 7.6106 (n=10) |
| GlobalClock_kNN | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalClock_kNN | LT_drift | rare_clean_mean_gap | 0.2510 ± 0.0139 (n=10) |
| ModelClock_kNN_dev | S1_sev | pre_drift_cum_gap | 207.4890 ± 9.3051 (n=10) |
| ModelClock_kNN_dev | S1_sev | post_drift_cum_gap | 605.1447 ± 10.9736 (n=10) |
| ModelClock_kNN_dev | S1_sev | active_drift_cum_gap | 204.5582 ± 5.7406 (n=10) |
| ModelClock_kNN_dev | S1_sev | clean_post_cum_gap | 400.5866 ± 8.4140 (n=10) |
| ModelClock_kNN_dev | S1_sev | delta_cf_total | 111.3645 ± 11.0521 (n=10) |
| ModelClock_kNN_dev | S1_sev | delta_cf_active_drift | 106.6735 ± 9.6512 (n=10) |
| ModelClock_kNN_dev | S1_sev | delta_cf_clean_post | 4.6910 ± 3.4817 (n=10) |
| ModelClock_kNN_dev | S1_sev | delta_cf_never_drifted_post | 4.6910 ± 3.4817 (n=10) |
| ModelClock_kNN_dev | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_dev | S1_unseen | pre_drift_cum_gap | 207.4890 ± 9.3051 (n=10) |
| ModelClock_kNN_dev | S1_unseen | post_drift_cum_gap | 549.1712 ± 12.0442 (n=10) |
| ModelClock_kNN_dev | S1_unseen | active_drift_cum_gap | 192.2549 ± 7.8505 (n=10) |
| ModelClock_kNN_dev | S1_unseen | clean_post_cum_gap | 356.9163 ± 9.8050 (n=10) |
| ModelClock_kNN_dev | S1_unseen | delta_cf_total | 55.3910 ± 7.5025 (n=10) |
| ModelClock_kNN_dev | S1_unseen | delta_cf_active_drift | 52.2687 ± 7.5138 (n=10) |
| ModelClock_kNN_dev | S1_unseen | delta_cf_clean_post | 3.1223 ± 3.5098 (n=10) |
| ModelClock_kNN_dev | S1_unseen | delta_cf_never_drifted_post | 3.1223 ± 3.5098 (n=10) |
| ModelClock_kNN_dev | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_dev | S2_seq | pre_drift_cum_gap | 207.4890 ± 9.3051 (n=10) |
| ModelClock_kNN_dev | S2_seq | post_drift_cum_gap | 606.4803 ± 12.1389 (n=10) |
| ModelClock_kNN_dev | S2_seq | active_drift_cum_gap | 248.1789 ± 6.5497 (n=10) |
| ModelClock_kNN_dev | S2_seq | clean_post_cum_gap | 358.3014 ± 8.6873 (n=10) |
| ModelClock_kNN_dev | S2_seq | delta_cf_total | 112.7001 ± 13.5402 (n=10) |
| ModelClock_kNN_dev | S2_seq | delta_cf_active_drift | 108.6021 ± 11.5627 (n=10) |
| ModelClock_kNN_dev | S2_seq | delta_cf_clean_post | 4.0980 ± 3.1006 (n=10) |
| ModelClock_kNN_dev | S2_seq | delta_cf_never_drifted_post | 3.9891 ± 3.3373 (n=10) |
| ModelClock_kNN_dev | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_dev | S3_global | pre_drift_cum_gap | 207.4890 ± 9.3051 (n=10) |
| ModelClock_kNN_dev | S3_global | post_drift_cum_gap | 654.6484 ± 17.1029 (n=10) |
| ModelClock_kNN_dev | S3_global | active_drift_cum_gap | 654.6484 ± 17.1029 (n=10) |
| ModelClock_kNN_dev | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_dev | S3_global | delta_cf_total | 160.8681 ± 19.0218 (n=10) |
| ModelClock_kNN_dev | S3_global | delta_cf_active_drift | 160.8681 ± 19.0218 (n=10) |
| ModelClock_kNN_dev | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_dev | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_dev | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_dev | Recovery | pre_drift_cum_gap | 207.4890 ± 9.3051 (n=10) |
| ModelClock_kNN_dev | Recovery | post_drift_cum_gap | 582.9704 ± 10.5164 (n=10) |
| ModelClock_kNN_dev | Recovery | active_drift_cum_gap | 111.5995 ± 3.5882 (n=10) |
| ModelClock_kNN_dev | Recovery | clean_post_cum_gap | 400.3478 ± 8.7132 (n=10) |
| ModelClock_kNN_dev | Recovery | delta_cf_total | 89.1901 ± 11.7810 (n=10) |
| ModelClock_kNN_dev | Recovery | delta_cf_active_drift | 65.6302 ± 7.4570 (n=10) |
| ModelClock_kNN_dev | Recovery | delta_cf_clean_post | 4.4522 ± 5.4349 (n=10) |
| ModelClock_kNN_dev | Recovery | delta_cf_never_drifted_post | 4.4522 ± 5.4349 (n=10) |
| ModelClock_kNN_dev | Recovery | delta_cf_post_recovery | 19.1078 ± 4.4906 (n=10) |
| ModelClock_kNN_dev | Recovery | post_recovery_cum_gap | 71.0231 ± 5.2887 (n=10) |
| ModelClock_kNN_dev | LT_clean | pre_drift_cum_gap | 385.6250 ± 8.1813 (n=10) |
| ModelClock_kNN_dev | LT_clean | post_drift_cum_gap | 1121.4709 ± 19.1513 (n=10) |
| ModelClock_kNN_dev | LT_clean | active_drift_cum_gap | 461.5257 ± 12.3457 (n=10) |
| ModelClock_kNN_dev | LT_clean | clean_post_cum_gap | 659.9452 ± 15.2959 (n=10) |
| ModelClock_kNN_dev | LT_clean | delta_cf_total | 221.9763 ± 10.5911 (n=10) |
| ModelClock_kNN_dev | LT_clean | delta_cf_active_drift | 220.1760 ± 12.4062 (n=10) |
| ModelClock_kNN_dev | LT_clean | delta_cf_clean_post | 1.8002 ± 7.9627 (n=10) |
| ModelClock_kNN_dev | LT_clean | delta_cf_never_drifted_post | 1.8002 ± 7.9627 (n=10) |
| ModelClock_kNN_dev | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_dev | LT_clean | rare_clean_mean_gap | 0.2538 ± 0.0097 (n=10) |
| ModelClock_kNN_dev | LT_drift | pre_drift_cum_gap | 385.6250 ± 8.1813 (n=10) |
| ModelClock_kNN_dev | LT_drift | post_drift_cum_gap | 906.3635 ± 20.2515 (n=10) |
| ModelClock_kNN_dev | LT_drift | active_drift_cum_gap | 53.2723 ± 4.8026 (n=10) |
| ModelClock_kNN_dev | LT_drift | clean_post_cum_gap | 853.0911 ± 20.1359 (n=10) |
| ModelClock_kNN_dev | LT_drift | delta_cf_total | 6.8688 ± 8.1041 (n=10) |
| ModelClock_kNN_dev | LT_drift | delta_cf_active_drift | 9.4451 ± 4.0723 (n=10) |
| ModelClock_kNN_dev | LT_drift | delta_cf_clean_post | -2.5762 ± 5.9146 (n=10) |
| ModelClock_kNN_dev | LT_drift | delta_cf_never_drifted_post | -2.5762 ± 5.9146 (n=10) |
| ModelClock_kNN_dev | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_dev | LT_drift | rare_clean_mean_gap | 0.2461 ± 0.0108 (n=10) |
| ModelClock_kNN_drift | S1_sev | pre_drift_cum_gap | 207.5218 ± 7.6248 (n=10) |
| ModelClock_kNN_drift | S1_sev | post_drift_cum_gap | 597.7518 ± 11.6323 (n=10) |
| ModelClock_kNN_drift | S1_sev | active_drift_cum_gap | 188.9956 ± 8.0990 (n=10) |
| ModelClock_kNN_drift | S1_sev | clean_post_cum_gap | 408.7562 ± 9.5226 (n=10) |
| ModelClock_kNN_drift | S1_sev | delta_cf_total | 92.3082 ± 14.6681 (n=10) |
| ModelClock_kNN_drift | S1_sev | delta_cf_active_drift | 87.6709 ± 10.2204 (n=10) |
| ModelClock_kNN_drift | S1_sev | delta_cf_clean_post | 4.6373 ± 9.6629 (n=10) |
| ModelClock_kNN_drift | S1_sev | delta_cf_never_drifted_post | 4.6373 ± 9.6629 (n=10) |
| ModelClock_kNN_drift | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_drift | S1_unseen | pre_drift_cum_gap | 207.5218 ± 7.6248 (n=10) |
| ModelClock_kNN_drift | S1_unseen | post_drift_cum_gap | 548.9269 ± 11.0936 (n=10) |
| ModelClock_kNN_drift | S1_unseen | active_drift_cum_gap | 185.2927 ± 6.6468 (n=10) |
| ModelClock_kNN_drift | S1_unseen | clean_post_cum_gap | 363.6342 ± 8.1162 (n=10) |
| ModelClock_kNN_drift | S1_unseen | delta_cf_total | 43.4834 ± 12.4605 (n=10) |
| ModelClock_kNN_drift | S1_unseen | delta_cf_active_drift | 41.5572 ± 5.8074 (n=10) |
| ModelClock_kNN_drift | S1_unseen | delta_cf_clean_post | 1.9261 ± 7.6071 (n=10) |
| ModelClock_kNN_drift | S1_unseen | delta_cf_never_drifted_post | 1.9261 ± 7.6071 (n=10) |
| ModelClock_kNN_drift | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_drift | S2_seq | pre_drift_cum_gap | 207.5218 ± 7.6248 (n=10) |
| ModelClock_kNN_drift | S2_seq | post_drift_cum_gap | 597.8980 ± 11.7022 (n=10) |
| ModelClock_kNN_drift | S2_seq | active_drift_cum_gap | 233.0203 ± 9.0633 (n=10) |
| ModelClock_kNN_drift | S2_seq | clean_post_cum_gap | 364.8777 ± 8.0101 (n=10) |
| ModelClock_kNN_drift | S2_seq | delta_cf_total | 92.4544 ± 13.9974 (n=10) |
| ModelClock_kNN_drift | S2_seq | delta_cf_active_drift | 90.7736 ± 10.7909 (n=10) |
| ModelClock_kNN_drift | S2_seq | delta_cf_clean_post | 1.6808 ± 7.7861 (n=10) |
| ModelClock_kNN_drift | S2_seq | delta_cf_never_drifted_post | 0.2218 ± 7.1489 (n=10) |
| ModelClock_kNN_drift | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_drift | S3_global | pre_drift_cum_gap | 207.5218 ± 7.6248 (n=10) |
| ModelClock_kNN_drift | S3_global | post_drift_cum_gap | 623.7304 ± 12.0255 (n=10) |
| ModelClock_kNN_drift | S3_global | active_drift_cum_gap | 623.7304 ± 12.0255 (n=10) |
| ModelClock_kNN_drift | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_drift | S3_global | delta_cf_total | 118.2868 ± 12.9161 (n=10) |
| ModelClock_kNN_drift | S3_global | delta_cf_active_drift | 118.2868 ± 12.9161 (n=10) |
| ModelClock_kNN_drift | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_drift | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_drift | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_drift | Recovery | pre_drift_cum_gap | 207.5218 ± 7.6248 (n=10) |
| ModelClock_kNN_drift | Recovery | post_drift_cum_gap | 583.3889 ± 16.0730 (n=10) |
| ModelClock_kNN_drift | Recovery | active_drift_cum_gap | 100.3308 ± 5.3757 (n=10) |
| ModelClock_kNN_drift | Recovery | clean_post_cum_gap | 407.0476 ± 10.5215 (n=10) |
| ModelClock_kNN_drift | Recovery | delta_cf_total | 77.9454 ± 14.6364 (n=10) |
| ModelClock_kNN_drift | Recovery | delta_cf_active_drift | 54.0029 ± 7.1620 (n=10) |
| ModelClock_kNN_drift | Recovery | delta_cf_clean_post | 2.9287 ± 11.1898 (n=10) |
| ModelClock_kNN_drift | Recovery | delta_cf_never_drifted_post | 2.9287 ± 11.1898 (n=10) |
| ModelClock_kNN_drift | Recovery | delta_cf_post_recovery | 21.0138 ± 8.3676 (n=10) |
| ModelClock_kNN_drift | Recovery | post_recovery_cum_gap | 76.0106 ± 9.4225 (n=10) |
| ModelClock_kNN_drift | LT_clean | pre_drift_cum_gap | 387.8480 ± 10.0782 (n=10) |
| ModelClock_kNN_drift | LT_clean | post_drift_cum_gap | 1099.2375 ± 20.4968 (n=10) |
| ModelClock_kNN_drift | LT_clean | active_drift_cum_gap | 439.2563 ± 15.1448 (n=10) |
| ModelClock_kNN_drift | LT_clean | clean_post_cum_gap | 659.9812 ± 16.8624 (n=10) |
| ModelClock_kNN_drift | LT_clean | delta_cf_total | 175.8235 ± 25.5261 (n=10) |
| ModelClock_kNN_drift | LT_clean | delta_cf_active_drift | 182.1855 ± 17.8941 (n=10) |
| ModelClock_kNN_drift | LT_clean | delta_cf_clean_post | -6.3620 ± 16.6804 (n=10) |
| ModelClock_kNN_drift | LT_clean | delta_cf_never_drifted_post | -6.3620 ± 16.6804 (n=10) |
| ModelClock_kNN_drift | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_drift | LT_clean | rare_clean_mean_gap | 0.2631 ± 0.0092 (n=10) |
| ModelClock_kNN_drift | LT_drift | pre_drift_cum_gap | 387.8480 ± 10.0782 (n=10) |
| ModelClock_kNN_drift | LT_drift | post_drift_cum_gap | 920.1528 ± 21.7597 (n=10) |
| ModelClock_kNN_drift | LT_drift | active_drift_cum_gap | 53.1040 ± 2.6789 (n=10) |
| ModelClock_kNN_drift | LT_drift | clean_post_cum_gap | 867.0489 ± 20.6348 (n=10) |
| ModelClock_kNN_drift | LT_drift | delta_cf_total | -3.2611 ± 6.0227 (n=10) |
| ModelClock_kNN_drift | LT_drift | delta_cf_active_drift | 5.8408 ± 2.2603 (n=10) |
| ModelClock_kNN_drift | LT_drift | delta_cf_clean_post | -9.1019 ± 6.8476 (n=10) |
| ModelClock_kNN_drift | LT_drift | delta_cf_never_drifted_post | -9.1019 ± 6.8476 (n=10) |
| ModelClock_kNN_drift | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ModelClock_kNN_drift | LT_drift | rare_clean_mean_gap | 0.2529 ± 0.0174 (n=10) |
| SlidingWindow_kNN | S1_sev | pre_drift_cum_gap | 208.3226 ± 9.4488 (n=10) |
| SlidingWindow_kNN | S1_sev | post_drift_cum_gap | 606.8639 ± 13.0570 (n=10) |
| SlidingWindow_kNN | S1_sev | active_drift_cum_gap | 203.0541 ± 6.0845 (n=10) |
| SlidingWindow_kNN | S1_sev | clean_post_cum_gap | 403.8098 ± 10.2941 (n=10) |
| SlidingWindow_kNN | S1_sev | delta_cf_total | 101.8156 ± 10.3093 (n=10) |
| SlidingWindow_kNN | S1_sev | delta_cf_active_drift | 98.5243 ± 7.0112 (n=10) |
| SlidingWindow_kNN | S1_sev | delta_cf_clean_post | 3.2913 ± 6.8397 (n=10) |
| SlidingWindow_kNN | S1_sev | delta_cf_never_drifted_post | 3.2913 ± 6.8397 (n=10) |
| SlidingWindow_kNN | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| SlidingWindow_kNN | S1_unseen | pre_drift_cum_gap | 208.3226 ± 9.4488 (n=10) |
| SlidingWindow_kNN | S1_unseen | post_drift_cum_gap | 557.9843 ± 10.2525 (n=10) |
| SlidingWindow_kNN | S1_unseen | active_drift_cum_gap | 191.6968 ± 8.5839 (n=10) |
| SlidingWindow_kNN | S1_unseen | clean_post_cum_gap | 366.2875 ± 8.6939 (n=10) |
| SlidingWindow_kNN | S1_unseen | delta_cf_total | 52.9359 ± 7.0204 (n=10) |
| SlidingWindow_kNN | S1_unseen | delta_cf_active_drift | 53.0889 ± 6.4441 (n=10) |
| SlidingWindow_kNN | S1_unseen | delta_cf_clean_post | -0.1530 ± 3.5022 (n=10) |
| SlidingWindow_kNN | S1_unseen | delta_cf_never_drifted_post | -0.1530 ± 3.5022 (n=10) |
| SlidingWindow_kNN | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| SlidingWindow_kNN | S2_seq | pre_drift_cum_gap | 208.3226 ± 9.4488 (n=10) |
| SlidingWindow_kNN | S2_seq | post_drift_cum_gap | 615.4709 ± 21.7045 (n=10) |
| SlidingWindow_kNN | S2_seq | active_drift_cum_gap | 252.6710 ± 17.1605 (n=10) |
| SlidingWindow_kNN | S2_seq | clean_post_cum_gap | 362.7999 ± 11.8338 (n=10) |
| SlidingWindow_kNN | S2_seq | delta_cf_total | 110.4226 ± 20.7119 (n=10) |
| SlidingWindow_kNN | S2_seq | delta_cf_active_drift | 107.8167 ± 18.2033 (n=10) |
| SlidingWindow_kNN | S2_seq | delta_cf_clean_post | 2.6059 ± 6.9461 (n=10) |
| SlidingWindow_kNN | S2_seq | delta_cf_never_drifted_post | 2.8536 ± 6.9542 (n=10) |
| SlidingWindow_kNN | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| SlidingWindow_kNN | S3_global | pre_drift_cum_gap | 208.3226 ± 9.4488 (n=10) |
| SlidingWindow_kNN | S3_global | post_drift_cum_gap | 662.2721 ± 11.9529 (n=10) |
| SlidingWindow_kNN | S3_global | active_drift_cum_gap | 662.2721 ± 11.9529 (n=10) |
| SlidingWindow_kNN | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| SlidingWindow_kNN | S3_global | delta_cf_total | 157.2238 ± 14.8040 (n=10) |
| SlidingWindow_kNN | S3_global | delta_cf_active_drift | 157.2238 ± 14.8040 (n=10) |
| SlidingWindow_kNN | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| SlidingWindow_kNN | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| SlidingWindow_kNN | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| SlidingWindow_kNN | Recovery | pre_drift_cum_gap | 208.3226 ± 9.4488 (n=10) |
| SlidingWindow_kNN | Recovery | post_drift_cum_gap | 593.5501 ± 13.4604 (n=10) |
| SlidingWindow_kNN | Recovery | active_drift_cum_gap | 108.5332 ± 3.3090 (n=10) |
| SlidingWindow_kNN | Recovery | clean_post_cum_gap | 403.9517 ± 8.9334 (n=10) |
| SlidingWindow_kNN | Recovery | delta_cf_total | 88.5017 ± 12.8907 (n=10) |
| SlidingWindow_kNN | Recovery | delta_cf_active_drift | 59.7226 ± 6.4527 (n=10) |
| SlidingWindow_kNN | Recovery | delta_cf_clean_post | 3.4331 ± 6.1816 (n=10) |
| SlidingWindow_kNN | Recovery | delta_cf_never_drifted_post | 3.4331 ± 6.1816 (n=10) |
| SlidingWindow_kNN | Recovery | delta_cf_post_recovery | 25.3460 ± 5.3727 (n=10) |
| SlidingWindow_kNN | Recovery | post_recovery_cum_gap | 81.0652 ± 6.2300 (n=10) |
| SlidingWindow_kNN | LT_clean | pre_drift_cum_gap | 409.6048 ± 11.6438 (n=10) |
| SlidingWindow_kNN | LT_clean | post_drift_cum_gap | 1144.8659 ± 21.1233 (n=10) |
| SlidingWindow_kNN | LT_clean | active_drift_cum_gap | 455.6082 ± 11.7867 (n=10) |
| SlidingWindow_kNN | LT_clean | clean_post_cum_gap | 689.2577 ± 16.3693 (n=10) |
| SlidingWindow_kNN | LT_clean | delta_cf_total | 201.7085 ± 17.1750 (n=10) |
| SlidingWindow_kNN | LT_clean | delta_cf_active_drift | 194.3975 ± 13.7623 (n=10) |
| SlidingWindow_kNN | LT_clean | delta_cf_clean_post | 7.3110 ± 10.3429 (n=10) |
| SlidingWindow_kNN | LT_clean | delta_cf_never_drifted_post | 7.3110 ± 10.3429 (n=10) |
| SlidingWindow_kNN | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| SlidingWindow_kNN | LT_clean | rare_clean_mean_gap | 0.2732 ± 0.0081 (n=10) |
| SlidingWindow_kNN | LT_drift | pre_drift_cum_gap | 409.6048 ± 11.6438 (n=10) |
| SlidingWindow_kNN | LT_drift | post_drift_cum_gap | 943.9253 ± 15.8529 (n=10) |
| SlidingWindow_kNN | LT_drift | active_drift_cum_gap | 53.6425 ± 5.0401 (n=10) |
| SlidingWindow_kNN | LT_drift | clean_post_cum_gap | 890.2828 ± 16.1432 (n=10) |
| SlidingWindow_kNN | LT_drift | delta_cf_total | 0.7679 ± 8.4401 (n=10) |
| SlidingWindow_kNN | LT_drift | delta_cf_active_drift | 4.7470 ± 3.7678 (n=10) |
| SlidingWindow_kNN | LT_drift | delta_cf_clean_post | -3.9791 ± 6.2845 (n=10) |
| SlidingWindow_kNN | LT_drift | delta_cf_never_drifted_post | -3.9791 ± 6.2845 (n=10) |
| SlidingWindow_kNN | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| SlidingWindow_kNN | LT_drift | rare_clean_mean_gap | 0.2619 ± 0.0111 (n=10) |
| LocalClock_kNN_dev | S1_sev | pre_drift_cum_gap | 208.5570 ± 9.0359 (n=10) |
| LocalClock_kNN_dev | S1_sev | post_drift_cum_gap | 613.3326 ± 12.1100 (n=10) |
| LocalClock_kNN_dev | S1_sev | active_drift_cum_gap | 209.2733 ± 6.4416 (n=10) |
| LocalClock_kNN_dev | S1_sev | clean_post_cum_gap | 404.0592 ± 8.1505 (n=10) |
| LocalClock_kNN_dev | S1_sev | delta_cf_total | 111.4603 ± 10.5672 (n=10) |
| LocalClock_kNN_dev | S1_sev | delta_cf_active_drift | 110.2418 ± 9.9786 (n=10) |
| LocalClock_kNN_dev | S1_sev | delta_cf_clean_post | 1.2185 ± 2.0505 (n=10) |
| LocalClock_kNN_dev | S1_sev | delta_cf_never_drifted_post | 1.2185 ± 2.0505 (n=10) |
| LocalClock_kNN_dev | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_dev | S1_unseen | pre_drift_cum_gap | 208.5570 ± 9.0359 (n=10) |
| LocalClock_kNN_dev | S1_unseen | post_drift_cum_gap | 551.9862 ± 8.1889 (n=10) |
| LocalClock_kNN_dev | S1_unseen | active_drift_cum_gap | 192.4326 ± 5.5973 (n=10) |
| LocalClock_kNN_dev | S1_unseen | clean_post_cum_gap | 359.5536 ± 10.6781 (n=10) |
| LocalClock_kNN_dev | S1_unseen | delta_cf_total | 50.1140 ± 4.9046 (n=10) |
| LocalClock_kNN_dev | S1_unseen | delta_cf_active_drift | 51.2683 ± 4.7736 (n=10) |
| LocalClock_kNN_dev | S1_unseen | delta_cf_clean_post | -1.1544 ± 2.0071 (n=10) |
| LocalClock_kNN_dev | S1_unseen | delta_cf_never_drifted_post | -1.1544 ± 2.0071 (n=10) |
| LocalClock_kNN_dev | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_dev | S2_seq | pre_drift_cum_gap | 208.5570 ± 9.0359 (n=10) |
| LocalClock_kNN_dev | S2_seq | post_drift_cum_gap | 615.8393 ± 12.6188 (n=10) |
| LocalClock_kNN_dev | S2_seq | active_drift_cum_gap | 253.3284 ± 7.8199 (n=10) |
| LocalClock_kNN_dev | S2_seq | clean_post_cum_gap | 362.5109 ± 8.0299 (n=10) |
| LocalClock_kNN_dev | S2_seq | delta_cf_total | 113.9670 ± 9.0140 (n=10) |
| LocalClock_kNN_dev | S2_seq | delta_cf_active_drift | 113.1532 ± 8.5378 (n=10) |
| LocalClock_kNN_dev | S2_seq | delta_cf_clean_post | 0.8138 ± 2.3157 (n=10) |
| LocalClock_kNN_dev | S2_seq | delta_cf_never_drifted_post | 0.8138 ± 2.3157 (n=10) |
| LocalClock_kNN_dev | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_dev | S3_global | pre_drift_cum_gap | 208.5570 ± 9.0359 (n=10) |
| LocalClock_kNN_dev | S3_global | post_drift_cum_gap | 671.6579 ± 16.8465 (n=10) |
| LocalClock_kNN_dev | S3_global | active_drift_cum_gap | 671.6579 ± 16.8465 (n=10) |
| LocalClock_kNN_dev | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_dev | S3_global | delta_cf_total | 169.7856 ± 18.8480 (n=10) |
| LocalClock_kNN_dev | S3_global | delta_cf_active_drift | 169.7856 ± 18.8480 (n=10) |
| LocalClock_kNN_dev | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_dev | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_dev | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_dev | Recovery | pre_drift_cum_gap | 208.5570 ± 9.0359 (n=10) |
| LocalClock_kNN_dev | Recovery | post_drift_cum_gap | 586.2105 ± 12.8676 (n=10) |
| LocalClock_kNN_dev | Recovery | active_drift_cum_gap | 114.1168 ± 3.5144 (n=10) |
| LocalClock_kNN_dev | Recovery | clean_post_cum_gap | 403.5965 ± 8.4057 (n=10) |
| LocalClock_kNN_dev | Recovery | delta_cf_total | 84.3382 ± 10.1389 (n=10) |
| LocalClock_kNN_dev | Recovery | delta_cf_active_drift | 67.8599 ± 7.8213 (n=10) |
| LocalClock_kNN_dev | Recovery | delta_cf_clean_post | 0.7558 ± 1.8863 (n=10) |
| LocalClock_kNN_dev | Recovery | delta_cf_never_drifted_post | 0.7558 ± 1.8863 (n=10) |
| LocalClock_kNN_dev | Recovery | delta_cf_post_recovery | 15.7225 ± 4.1048 (n=10) |
| LocalClock_kNN_dev | Recovery | post_recovery_cum_gap | 68.4972 ± 4.2248 (n=10) |
| LocalClock_kNN_dev | LT_clean | pre_drift_cum_gap | 390.1819 ± 8.3338 (n=10) |
| LocalClock_kNN_dev | LT_clean | post_drift_cum_gap | 1131.0416 ± 19.4816 (n=10) |
| LocalClock_kNN_dev | LT_clean | active_drift_cum_gap | 472.2075 ± 14.6164 (n=10) |
| LocalClock_kNN_dev | LT_clean | clean_post_cum_gap | 658.8341 ± 14.9085 (n=10) |
| LocalClock_kNN_dev | LT_clean | delta_cf_total | 224.8368 ± 16.5356 (n=10) |
| LocalClock_kNN_dev | LT_clean | delta_cf_active_drift | 226.8930 ± 15.9622 (n=10) |
| LocalClock_kNN_dev | LT_clean | delta_cf_clean_post | -2.0563 ± 5.4378 (n=10) |
| LocalClock_kNN_dev | LT_clean | delta_cf_never_drifted_post | -2.0563 ± 5.4378 (n=10) |
| LocalClock_kNN_dev | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_dev | LT_clean | rare_clean_mean_gap | 0.2488 ± 0.0108 (n=10) |
| LocalClock_kNN_dev | LT_drift | pre_drift_cum_gap | 390.1819 ± 8.3338 (n=10) |
| LocalClock_kNN_dev | LT_drift | post_drift_cum_gap | 918.3086 ± 22.1093 (n=10) |
| LocalClock_kNN_dev | LT_drift | active_drift_cum_gap | 53.8915 ± 4.2304 (n=10) |
| LocalClock_kNN_dev | LT_drift | clean_post_cum_gap | 864.4170 ± 21.1569 (n=10) |
| LocalClock_kNN_dev | LT_drift | delta_cf_total | 12.1037 ± 4.9021 (n=10) |
| LocalClock_kNN_dev | LT_drift | delta_cf_active_drift | 10.0491 ± 3.4721 (n=10) |
| LocalClock_kNN_dev | LT_drift | delta_cf_clean_post | 2.0546 ± 4.3054 (n=10) |
| LocalClock_kNN_dev | LT_drift | delta_cf_never_drifted_post | 2.0546 ± 4.3054 (n=10) |
| LocalClock_kNN_dev | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_dev | LT_drift | rare_clean_mean_gap | 0.2431 ± 0.0119 (n=10) |
| LocalClock_kNN_drift | S1_sev | pre_drift_cum_gap | 212.3047 ± 9.0350 (n=10) |
| LocalClock_kNN_drift | S1_sev | post_drift_cum_gap | 596.3010 ± 7.3639 (n=10) |
| LocalClock_kNN_drift | S1_sev | active_drift_cum_gap | 187.0171 ± 5.3723 (n=10) |
| LocalClock_kNN_drift | S1_sev | clean_post_cum_gap | 409.2839 ± 5.9837 (n=10) |
| LocalClock_kNN_drift | S1_sev | delta_cf_total | 84.9817 ± 9.5267 (n=10) |
| LocalClock_kNN_drift | S1_sev | delta_cf_active_drift | 84.3727 ± 9.3414 (n=10) |
| LocalClock_kNN_drift | S1_sev | delta_cf_clean_post | 0.6090 ± 2.9259 (n=10) |
| LocalClock_kNN_drift | S1_sev | delta_cf_never_drifted_post | 0.6090 ± 2.9259 (n=10) |
| LocalClock_kNN_drift | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_drift | S1_unseen | pre_drift_cum_gap | 212.3047 ± 9.0350 (n=10) |
| LocalClock_kNN_drift | S1_unseen | post_drift_cum_gap | 548.7493 ± 13.2258 (n=10) |
| LocalClock_kNN_drift | S1_unseen | active_drift_cum_gap | 182.6521 ± 8.4266 (n=10) |
| LocalClock_kNN_drift | S1_unseen | clean_post_cum_gap | 366.0972 ± 11.8912 (n=10) |
| LocalClock_kNN_drift | S1_unseen | delta_cf_total | 37.4300 ± 6.3549 (n=10) |
| LocalClock_kNN_drift | S1_unseen | delta_cf_active_drift | 39.6417 ± 7.0614 (n=10) |
| LocalClock_kNN_drift | S1_unseen | delta_cf_clean_post | -2.2118 ± 4.1149 (n=10) |
| LocalClock_kNN_drift | S1_unseen | delta_cf_never_drifted_post | -2.2118 ± 4.1149 (n=10) |
| LocalClock_kNN_drift | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_drift | S2_seq | pre_drift_cum_gap | 212.3047 ± 9.0350 (n=10) |
| LocalClock_kNN_drift | S2_seq | post_drift_cum_gap | 597.4203 ± 8.1833 (n=10) |
| LocalClock_kNN_drift | S2_seq | active_drift_cum_gap | 231.4295 ± 7.4047 (n=10) |
| LocalClock_kNN_drift | S2_seq | clean_post_cum_gap | 365.9908 ± 9.2396 (n=10) |
| LocalClock_kNN_drift | S2_seq | delta_cf_total | 86.1010 ± 7.0701 (n=10) |
| LocalClock_kNN_drift | S2_seq | delta_cf_active_drift | 86.3768 ± 8.8237 (n=10) |
| LocalClock_kNN_drift | S2_seq | delta_cf_clean_post | -0.2758 ± 2.5168 (n=10) |
| LocalClock_kNN_drift | S2_seq | delta_cf_never_drifted_post | -0.2758 ± 2.5168 (n=10) |
| LocalClock_kNN_drift | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_drift | S3_global | pre_drift_cum_gap | 212.3047 ± 9.0350 (n=10) |
| LocalClock_kNN_drift | S3_global | post_drift_cum_gap | 638.5651 ± 9.9091 (n=10) |
| LocalClock_kNN_drift | S3_global | active_drift_cum_gap | 638.5651 ± 9.9091 (n=10) |
| LocalClock_kNN_drift | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_drift | S3_global | delta_cf_total | 127.2457 ± 13.3036 (n=10) |
| LocalClock_kNN_drift | S3_global | delta_cf_active_drift | 127.2457 ± 13.3036 (n=10) |
| LocalClock_kNN_drift | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_drift | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_drift | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_drift | Recovery | pre_drift_cum_gap | 212.3047 ± 9.0350 (n=10) |
| LocalClock_kNN_drift | Recovery | post_drift_cum_gap | 586.1186 ± 10.8266 (n=10) |
| LocalClock_kNN_drift | Recovery | active_drift_cum_gap | 98.1998 ± 5.5116 (n=10) |
| LocalClock_kNN_drift | Recovery | clean_post_cum_gap | 410.0322 ± 5.3044 (n=10) |
| LocalClock_kNN_drift | Recovery | delta_cf_total | 74.7992 ± 12.9881 (n=10) |
| LocalClock_kNN_drift | Recovery | delta_cf_active_drift | 49.7069 ± 8.2245 (n=10) |
| LocalClock_kNN_drift | Recovery | delta_cf_clean_post | 1.3573 ± 3.7605 (n=10) |
| LocalClock_kNN_drift | Recovery | delta_cf_never_drifted_post | 1.3573 ± 3.7605 (n=10) |
| LocalClock_kNN_drift | Recovery | delta_cf_post_recovery | 23.7351 ± 7.8356 (n=10) |
| LocalClock_kNN_drift | Recovery | post_recovery_cum_gap | 77.8866 ± 7.4257 (n=10) |
| LocalClock_kNN_drift | LT_clean | pre_drift_cum_gap | 393.9866 ± 12.2117 (n=10) |
| LocalClock_kNN_drift | LT_clean | post_drift_cum_gap | 1095.6869 ± 15.0794 (n=10) |
| LocalClock_kNN_drift | LT_clean | active_drift_cum_gap | 421.8019 ± 11.5153 (n=10) |
| LocalClock_kNN_drift | LT_clean | clean_post_cum_gap | 673.8849 ± 16.7128 (n=10) |
| LocalClock_kNN_drift | LT_clean | delta_cf_total | 176.9208 ± 16.2334 (n=10) |
| LocalClock_kNN_drift | LT_clean | delta_cf_active_drift | 172.2638 ± 11.5291 (n=10) |
| LocalClock_kNN_drift | LT_clean | delta_cf_clean_post | 4.6570 ± 6.6897 (n=10) |
| LocalClock_kNN_drift | LT_clean | delta_cf_never_drifted_post | 4.6570 ± 6.6897 (n=10) |
| LocalClock_kNN_drift | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_drift | LT_clean | rare_clean_mean_gap | 0.2584 ± 0.0113 (n=10) |
| LocalClock_kNN_drift | LT_drift | pre_drift_cum_gap | 393.9866 ± 12.2117 (n=10) |
| LocalClock_kNN_drift | LT_drift | post_drift_cum_gap | 928.5169 ± 15.9724 (n=10) |
| LocalClock_kNN_drift | LT_drift | active_drift_cum_gap | 52.9939 ± 3.2686 (n=10) |
| LocalClock_kNN_drift | LT_drift | clean_post_cum_gap | 875.5230 ± 14.9311 (n=10) |
| LocalClock_kNN_drift | LT_drift | delta_cf_total | 9.7508 ± 4.9288 (n=10) |
| LocalClock_kNN_drift | LT_drift | delta_cf_active_drift | 9.2639 ± 1.7918 (n=10) |
| LocalClock_kNN_drift | LT_drift | delta_cf_clean_post | 0.4869 ± 4.1327 (n=10) |
| LocalClock_kNN_drift | LT_drift | delta_cf_never_drifted_post | 0.4869 ± 4.1327 (n=10) |
| LocalClock_kNN_drift | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalClock_kNN_drift | LT_drift | rare_clean_mean_gap | 0.2577 ± 0.0115 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | pre_drift_cum_gap | 208.0375 ± 8.1787 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | post_drift_cum_gap | 576.9655 ± 9.6688 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | active_drift_cum_gap | 181.4257 ± 6.3106 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | clean_post_cum_gap | 395.5398 ± 6.4499 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | delta_cf_total | 84.8796 ± 6.3370 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | delta_cf_active_drift | 82.9178 ± 7.3371 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | delta_cf_clean_post | 1.9618 ± 3.3217 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | delta_cf_never_drifted_post | 1.9618 ± 3.3217 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_unseen | pre_drift_cum_gap | 208.0375 ± 8.1787 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_unseen | post_drift_cum_gap | 528.9627 ± 11.8181 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_unseen | active_drift_cum_gap | 178.1365 ± 6.5323 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_unseen | clean_post_cum_gap | 350.8262 ± 9.9548 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_unseen | delta_cf_total | 36.8768 ± 7.9632 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_unseen | delta_cf_active_drift | 37.9843 ± 7.5597 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_unseen | delta_cf_clean_post | -1.1076 ± 3.7388 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_unseen | delta_cf_never_drifted_post | -1.1076 ± 3.7388 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_matched | S2_seq | pre_drift_cum_gap | 208.0375 ± 8.1787 (n=10) |
| GlobalTrig_GlobalDec_matched | S2_seq | post_drift_cum_gap | 585.3330 ± 14.5719 (n=10) |
| GlobalTrig_GlobalDec_matched | S2_seq | active_drift_cum_gap | 227.4677 ± 9.6984 (n=10) |
| GlobalTrig_GlobalDec_matched | S2_seq | clean_post_cum_gap | 357.8652 ± 7.3780 (n=10) |
| GlobalTrig_GlobalDec_matched | S2_seq | delta_cf_total | 93.2471 ± 14.0963 (n=10) |
| GlobalTrig_GlobalDec_matched | S2_seq | delta_cf_active_drift | 90.5296 ± 11.2024 (n=10) |
| GlobalTrig_GlobalDec_matched | S2_seq | delta_cf_clean_post | 2.7175 ± 6.2689 (n=10) |
| GlobalTrig_GlobalDec_matched | S2_seq | delta_cf_never_drifted_post | 2.3478 ± 6.0873 (n=10) |
| GlobalTrig_GlobalDec_matched | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | pre_drift_cum_gap | 208.0375 ± 8.1787 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | post_drift_cum_gap | 600.4001 ± 13.6732 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | active_drift_cum_gap | 600.4001 ± 13.6732 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | delta_cf_total | 108.3142 ± 13.1467 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | delta_cf_active_drift | 108.3142 ± 13.1467 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | pre_drift_cum_gap | 208.0375 ± 8.1787 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | post_drift_cum_gap | 567.0524 ± 13.8545 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | active_drift_cum_gap | 95.0135 ± 3.9208 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | clean_post_cum_gap | 395.8044 ± 5.9283 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | delta_cf_total | 74.9665 ± 11.6636 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | delta_cf_active_drift | 49.4816 ± 5.7612 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | delta_cf_clean_post | 2.2264 ± 4.5500 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | delta_cf_never_drifted_post | 2.2264 ± 4.5500 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | delta_cf_post_recovery | 23.2585 ± 7.7640 (n=10) |
| GlobalTrig_GlobalDec_matched | Recovery | post_recovery_cum_gap | 76.2344 ± 7.7049 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | pre_drift_cum_gap | 385.4231 ± 10.9148 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | post_drift_cum_gap | 1085.9645 ± 18.9379 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | active_drift_cum_gap | 420.8482 ± 11.0668 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | clean_post_cum_gap | 665.1162 ± 16.9452 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | delta_cf_total | 191.6098 ± 16.0175 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | delta_cf_active_drift | 180.0157 ± 14.5299 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | delta_cf_clean_post | 11.5940 ± 7.3485 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | delta_cf_never_drifted_post | 11.5940 ± 7.3485 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | rare_clean_mean_gap | 0.2596 ± 0.0129 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | pre_drift_cum_gap | 385.4231 ± 10.9148 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | post_drift_cum_gap | 904.6617 ± 24.7358 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | active_drift_cum_gap | 51.5600 ± 4.1934 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | clean_post_cum_gap | 853.1017 ± 25.6304 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | delta_cf_total | 10.3070 ± 6.3113 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | delta_cf_active_drift | 7.2507 ± 3.3792 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | delta_cf_clean_post | 3.0563 ± 4.7676 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | delta_cf_never_drifted_post | 3.0563 ± 4.7676 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_drift | rare_clean_mean_gap | 0.2514 ± 0.0134 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | pre_drift_cum_gap | 207.9872 ± 8.2220 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | post_drift_cum_gap | 576.4246 ± 8.1015 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | active_drift_cum_gap | 179.8546 ± 6.3049 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | clean_post_cum_gap | 396.5700 ± 8.7811 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | delta_cf_total | 83.7843 ± 9.3199 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | delta_cf_active_drift | 81.4711 ± 6.4537 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | delta_cf_clean_post | 2.3132 ± 7.2751 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | delta_cf_never_drifted_post | 2.3132 ± 7.2751 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_unseen | pre_drift_cum_gap | 207.9872 ± 8.2220 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_unseen | post_drift_cum_gap | 529.1284 ± 11.1583 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_unseen | active_drift_cum_gap | 177.2591 ± 7.0099 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_unseen | clean_post_cum_gap | 351.8693 ± 9.4523 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_unseen | delta_cf_total | 36.4881 ± 7.1228 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_unseen | delta_cf_active_drift | 37.6622 ± 6.6710 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_unseen | delta_cf_clean_post | -1.1741 ± 3.8266 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_unseen | delta_cf_never_drifted_post | -1.1741 ± 3.8266 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_dev | S2_seq | pre_drift_cum_gap | 207.9872 ± 8.2220 (n=10) |
| GlobalTrig_GlobalDec_dev | S2_seq | post_drift_cum_gap | 581.0846 ± 12.0836 (n=10) |
| GlobalTrig_GlobalDec_dev | S2_seq | active_drift_cum_gap | 223.5045 ± 6.5755 (n=10) |
| GlobalTrig_GlobalDec_dev | S2_seq | clean_post_cum_gap | 357.5801 ± 7.9171 (n=10) |
| GlobalTrig_GlobalDec_dev | S2_seq | delta_cf_total | 88.4443 ± 12.9763 (n=10) |
| GlobalTrig_GlobalDec_dev | S2_seq | delta_cf_active_drift | 86.6344 ± 8.9967 (n=10) |
| GlobalTrig_GlobalDec_dev | S2_seq | delta_cf_clean_post | 1.8099 ± 7.3927 (n=10) |
| GlobalTrig_GlobalDec_dev | S2_seq | delta_cf_never_drifted_post | 1.0984 ± 7.1150 (n=10) |
| GlobalTrig_GlobalDec_dev | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | pre_drift_cum_gap | 207.9872 ± 8.2220 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | post_drift_cum_gap | 590.6129 ± 9.3443 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | active_drift_cum_gap | 590.6129 ± 9.3443 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | delta_cf_total | 97.9726 ± 11.2626 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | delta_cf_active_drift | 97.9726 ± 11.2626 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | pre_drift_cum_gap | 207.9872 ± 8.2220 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | post_drift_cum_gap | 567.3830 ± 13.8356 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | active_drift_cum_gap | 91.3440 ± 3.8883 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | clean_post_cum_gap | 396.6455 ± 8.4181 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | delta_cf_total | 74.7428 ± 12.4242 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | delta_cf_active_drift | 45.8524 ± 5.8802 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | delta_cf_clean_post | 2.3887 ± 6.1477 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | delta_cf_never_drifted_post | 2.3887 ± 6.1477 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | delta_cf_post_recovery | 26.5016 ± 6.4374 (n=10) |
| GlobalTrig_GlobalDec_dev | Recovery | post_recovery_cum_gap | 79.3935 ± 7.5131 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | pre_drift_cum_gap | 385.3424 ± 10.7759 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | post_drift_cum_gap | 1079.8157 ± 21.0803 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | active_drift_cum_gap | 410.8116 ± 9.9150 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | clean_post_cum_gap | 669.0041 ± 19.5680 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | delta_cf_total | 175.7117 ± 21.6520 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | delta_cf_active_drift | 166.3155 ± 15.2078 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | delta_cf_clean_post | 9.3962 ± 10.6863 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | delta_cf_never_drifted_post | 9.3962 ± 10.6863 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | rare_clean_mean_gap | 0.2631 ± 0.0145 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | pre_drift_cum_gap | 385.3424 ± 10.7759 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | post_drift_cum_gap | 908.5218 ± 27.2514 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | active_drift_cum_gap | 52.5499 ± 4.8541 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | clean_post_cum_gap | 855.9719 ± 27.7396 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | delta_cf_total | 4.4177 ± 10.3722 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | delta_cf_active_drift | 6.3429 ± 3.2722 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | delta_cf_clean_post | -1.9252 ± 9.3466 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | delta_cf_never_drifted_post | -1.9252 ± 9.3466 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_drift | rare_clean_mean_gap | 0.2519 ± 0.0211 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | pre_drift_cum_gap | 207.2635 ± 8.2468 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | post_drift_cum_gap | 575.3693 ± 12.3768 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | active_drift_cum_gap | 179.5842 ± 7.5192 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | clean_post_cum_gap | 395.7851 ± 8.4334 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | delta_cf_total | 81.7354 ± 11.4897 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | delta_cf_active_drift | 81.1220 ± 10.1075 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | delta_cf_clean_post | 0.6135 ± 2.3249 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | delta_cf_never_drifted_post | 0.6135 ± 2.3249 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalTrig_HardReset_kNN | S1_unseen | pre_drift_cum_gap | 207.2635 ± 8.2468 (n=10) |
| LocalTrig_HardReset_kNN | S1_unseen | post_drift_cum_gap | 526.6488 ± 9.6592 (n=10) |
| LocalTrig_HardReset_kNN | S1_unseen | active_drift_cum_gap | 174.9885 ± 5.4328 (n=10) |
| LocalTrig_HardReset_kNN | S1_unseen | clean_post_cum_gap | 351.6603 ± 9.0799 (n=10) |
| LocalTrig_HardReset_kNN | S1_unseen | delta_cf_total | 33.0149 ± 7.6312 (n=10) |
| LocalTrig_HardReset_kNN | S1_unseen | delta_cf_active_drift | 34.4944 ± 7.3095 (n=10) |
| LocalTrig_HardReset_kNN | S1_unseen | delta_cf_clean_post | -1.4795 ± 3.7292 (n=10) |
| LocalTrig_HardReset_kNN | S1_unseen | delta_cf_never_drifted_post | -1.4795 ± 3.7292 (n=10) |
| LocalTrig_HardReset_kNN | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalTrig_HardReset_kNN | S2_seq | pre_drift_cum_gap | 207.2635 ± 8.2468 (n=10) |
| LocalTrig_HardReset_kNN | S2_seq | post_drift_cum_gap | 582.1479 ± 8.9890 (n=10) |
| LocalTrig_HardReset_kNN | S2_seq | active_drift_cum_gap | 224.9518 ± 5.1222 (n=10) |
| LocalTrig_HardReset_kNN | S2_seq | clean_post_cum_gap | 357.1961 ± 8.4900 (n=10) |
| LocalTrig_HardReset_kNN | S2_seq | delta_cf_total | 88.5140 ± 8.1823 (n=10) |
| LocalTrig_HardReset_kNN | S2_seq | delta_cf_active_drift | 88.0988 ± 6.6243 (n=10) |
| LocalTrig_HardReset_kNN | S2_seq | delta_cf_clean_post | 0.4152 ± 2.1478 (n=10) |
| LocalTrig_HardReset_kNN | S2_seq | delta_cf_never_drifted_post | 0.4152 ± 2.1478 (n=10) |
| LocalTrig_HardReset_kNN | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | pre_drift_cum_gap | 207.2635 ± 8.2468 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | post_drift_cum_gap | 604.8546 ± 12.1348 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | active_drift_cum_gap | 604.8546 ± 12.1348 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | delta_cf_total | 111.2207 ± 11.6852 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | delta_cf_active_drift | 111.2207 ± 11.6852 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | pre_drift_cum_gap | 207.2635 ± 8.2468 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | post_drift_cum_gap | 570.8362 ± 10.0189 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | active_drift_cum_gap | 93.6589 ± 2.7008 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | clean_post_cum_gap | 395.1213 ± 8.0779 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | delta_cf_total | 77.2024 ± 8.2457 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | delta_cf_active_drift | 48.1967 ± 5.4958 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | delta_cf_clean_post | -0.0503 ± 2.1323 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | delta_cf_never_drifted_post | -0.0503 ± 2.1323 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | delta_cf_post_recovery | 29.0560 ± 4.6218 (n=10) |
| LocalTrig_HardReset_kNN | Recovery | post_recovery_cum_gap | 82.0560 ± 6.1968 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | pre_drift_cum_gap | 385.8538 ± 10.7489 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | post_drift_cum_gap | 1069.0481 ± 20.5990 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | active_drift_cum_gap | 411.5789 ± 9.7916 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | clean_post_cum_gap | 657.4692 ± 15.9046 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | delta_cf_total | 165.6773 ± 13.5203 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | delta_cf_active_drift | 168.5591 ± 14.0391 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | delta_cf_clean_post | -2.8818 ± 7.5694 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | delta_cf_never_drifted_post | -2.8818 ± 7.5694 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | rare_clean_mean_gap | 0.2526 ± 0.0157 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | pre_drift_cum_gap | 385.8538 ± 10.7489 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | post_drift_cum_gap | 908.0944 ± 19.9426 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | active_drift_cum_gap | 51.0288 ± 4.2348 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | clean_post_cum_gap | 857.0655 ± 20.5187 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | delta_cf_total | 4.7236 ± 6.7688 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | delta_cf_active_drift | 6.3711 ± 3.5691 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | delta_cf_clean_post | -1.6474 ± 7.1036 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | delta_cf_never_drifted_post | -1.6474 ± 7.1036 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| LocalTrig_HardReset_kNN | LT_drift | rare_clean_mean_gap | 0.2491 ± 0.0140 (n=10) |
| RL_Decay_kNN | S1_sev | pre_drift_cum_gap | 207.5398 ± 8.2743 (n=10) |
| RL_Decay_kNN | S1_sev | post_drift_cum_gap | 581.0755 ± 10.5628 (n=10) |
| RL_Decay_kNN | S1_sev | active_drift_cum_gap | 184.7151 ± 7.7841 (n=10) |
| RL_Decay_kNN | S1_sev | clean_post_cum_gap | 396.3604 ± 6.4785 (n=10) |
| RL_Decay_kNN | S1_sev | delta_cf_total | 86.7282 ± 9.3318 (n=10) |
| RL_Decay_kNN | S1_sev | delta_cf_active_drift | 85.8914 ± 9.3251 (n=10) |
| RL_Decay_kNN | S1_sev | delta_cf_clean_post | 0.8369 ± 2.6685 (n=10) |
| RL_Decay_kNN | S1_sev | delta_cf_never_drifted_post | 0.8369 ± 2.6685 (n=10) |
| RL_Decay_kNN | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| RL_Decay_kNN | S1_unseen | pre_drift_cum_gap | 207.5398 ± 8.2743 (n=10) |
| RL_Decay_kNN | S1_unseen | post_drift_cum_gap | 532.7807 ± 9.1558 (n=10) |
| RL_Decay_kNN | S1_unseen | active_drift_cum_gap | 179.7215 ± 6.1438 (n=10) |
| RL_Decay_kNN | S1_unseen | clean_post_cum_gap | 353.0592 ± 8.2267 (n=10) |
| RL_Decay_kNN | S1_unseen | delta_cf_total | 38.4334 ± 8.8823 (n=10) |
| RL_Decay_kNN | S1_unseen | delta_cf_active_drift | 38.3286 ± 6.7814 (n=10) |
| RL_Decay_kNN | S1_unseen | delta_cf_clean_post | 0.1048 ± 3.5462 (n=10) |
| RL_Decay_kNN | S1_unseen | delta_cf_never_drifted_post | 0.1048 ± 3.5462 (n=10) |
| RL_Decay_kNN | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| RL_Decay_kNN | S2_seq | pre_drift_cum_gap | 207.5398 ± 8.2743 (n=10) |
| RL_Decay_kNN | S2_seq | post_drift_cum_gap | 585.2434 ± 8.4016 (n=10) |
| RL_Decay_kNN | S2_seq | active_drift_cum_gap | 227.4954 ± 5.4702 (n=10) |
| RL_Decay_kNN | S2_seq | clean_post_cum_gap | 357.7480 ± 6.7773 (n=10) |
| RL_Decay_kNN | S2_seq | delta_cf_total | 90.8962 ± 6.9825 (n=10) |
| RL_Decay_kNN | S2_seq | delta_cf_active_drift | 90.2809 ± 6.6175 (n=10) |
| RL_Decay_kNN | S2_seq | delta_cf_clean_post | 0.6152 ± 2.3870 (n=10) |
| RL_Decay_kNN | S2_seq | delta_cf_never_drifted_post | 0.6152 ± 2.3870 (n=10) |
| RL_Decay_kNN | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| RL_Decay_kNN | S3_global | pre_drift_cum_gap | 207.5398 ± 8.2743 (n=10) |
| RL_Decay_kNN | S3_global | post_drift_cum_gap | 616.0086 ± 11.6380 (n=10) |
| RL_Decay_kNN | S3_global | active_drift_cum_gap | 616.0086 ± 11.6380 (n=10) |
| RL_Decay_kNN | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| RL_Decay_kNN | S3_global | delta_cf_total | 121.6613 ± 11.4212 (n=10) |
| RL_Decay_kNN | S3_global | delta_cf_active_drift | 121.6613 ± 11.4212 (n=10) |
| RL_Decay_kNN | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| RL_Decay_kNN | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| RL_Decay_kNN | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| RL_Decay_kNN | Recovery | pre_drift_cum_gap | 207.5398 ± 8.2743 (n=10) |
| RL_Decay_kNN | Recovery | post_drift_cum_gap | 572.3969 ± 13.0686 (n=10) |
| RL_Decay_kNN | Recovery | active_drift_cum_gap | 97.5525 ± 3.6623 (n=10) |
| RL_Decay_kNN | Recovery | clean_post_cum_gap | 395.6805 ± 7.5200 (n=10) |
| RL_Decay_kNN | Recovery | delta_cf_total | 78.0497 ± 12.3052 (n=10) |
| RL_Decay_kNN | Recovery | delta_cf_active_drift | 52.0114 ± 6.2783 (n=10) |
| RL_Decay_kNN | Recovery | delta_cf_clean_post | 0.1570 ± 2.0473 (n=10) |
| RL_Decay_kNN | Recovery | delta_cf_never_drifted_post | 0.1570 ± 2.0473 (n=10) |
| RL_Decay_kNN | Recovery | delta_cf_post_recovery | 25.8814 ± 6.8149 (n=10) |
| RL_Decay_kNN | Recovery | post_recovery_cum_gap | 79.1640 ± 6.7872 (n=10) |
| RL_Decay_kNN | LT_clean | pre_drift_cum_gap | 386.8768 ± 10.2036 (n=10) |
| RL_Decay_kNN | LT_clean | post_drift_cum_gap | 1079.0796 ± 27.5630 (n=10) |
| RL_Decay_kNN | LT_clean | active_drift_cum_gap | 423.7313 ± 14.1121 (n=10) |
| RL_Decay_kNN | LT_clean | clean_post_cum_gap | 655.3483 ± 18.6165 (n=10) |
| RL_Decay_kNN | LT_clean | delta_cf_total | 186.6255 ± 19.8069 (n=10) |
| RL_Decay_kNN | LT_clean | delta_cf_active_drift | 181.2683 ± 18.9992 (n=10) |
| RL_Decay_kNN | LT_clean | delta_cf_clean_post | 5.3572 ± 5.4988 (n=10) |
| RL_Decay_kNN | LT_clean | delta_cf_never_drifted_post | 5.3572 ± 5.4988 (n=10) |
| RL_Decay_kNN | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| RL_Decay_kNN | LT_clean | rare_clean_mean_gap | 0.2519 ± 0.0100 (n=10) |
| RL_Decay_kNN | LT_drift | pre_drift_cum_gap | 386.8768 ± 10.2036 (n=10) |
| RL_Decay_kNN | LT_drift | post_drift_cum_gap | 901.5065 ± 22.4824 (n=10) |
| RL_Decay_kNN | LT_drift | active_drift_cum_gap | 51.8869 ± 4.2708 (n=10) |
| RL_Decay_kNN | LT_drift | clean_post_cum_gap | 849.6197 ± 23.1549 (n=10) |
| RL_Decay_kNN | LT_drift | delta_cf_total | 9.0524 ± 5.2539 (n=10) |
| RL_Decay_kNN | LT_drift | delta_cf_active_drift | 8.3340 ± 3.0845 (n=10) |
| RL_Decay_kNN | LT_drift | delta_cf_clean_post | 0.7184 ± 3.5628 (n=10) |
| RL_Decay_kNN | LT_drift | delta_cf_never_drifted_post | 0.7184 ± 3.5628 (n=10) |
| RL_Decay_kNN | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| RL_Decay_kNN | LT_drift | rare_clean_mean_gap | 0.2473 ± 0.0128 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | pre_drift_cum_gap | 215.1954 ± 11.3660 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | post_drift_cum_gap | 589.8235 ± 12.1344 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | active_drift_cum_gap | 185.7313 ± 9.4598 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | clean_post_cum_gap | 404.0921 ± 7.5072 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | delta_cf_total | 88.9245 ± 9.5591 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | delta_cf_active_drift | 86.6791 ± 9.0516 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | delta_cf_clean_post | 2.2453 ± 7.4213 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | delta_cf_never_drifted_post | 2.2453 ± 7.4213 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| DiscountedLinUCB_Fixed | S1_unseen | pre_drift_cum_gap | 215.1954 ± 11.3660 (n=10) |
| DiscountedLinUCB_Fixed | S1_unseen | post_drift_cum_gap | 537.8608 ± 4.9622 (n=10) |
| DiscountedLinUCB_Fixed | S1_unseen | active_drift_cum_gap | 178.1198 ± 5.3630 (n=10) |
| DiscountedLinUCB_Fixed | S1_unseen | clean_post_cum_gap | 359.7410 ± 8.1137 (n=10) |
| DiscountedLinUCB_Fixed | S1_unseen | delta_cf_total | 36.9619 ± 6.6519 (n=10) |
| DiscountedLinUCB_Fixed | S1_unseen | delta_cf_active_drift | 38.2481 ± 5.7008 (n=10) |
| DiscountedLinUCB_Fixed | S1_unseen | delta_cf_clean_post | -1.2862 ± 6.7130 (n=10) |
| DiscountedLinUCB_Fixed | S1_unseen | delta_cf_never_drifted_post | -1.2862 ± 6.7130 (n=10) |
| DiscountedLinUCB_Fixed | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| DiscountedLinUCB_Fixed | S2_seq | pre_drift_cum_gap | 215.1954 ± 11.3660 (n=10) |
| DiscountedLinUCB_Fixed | S2_seq | post_drift_cum_gap | 588.8036 ± 14.9724 (n=10) |
| DiscountedLinUCB_Fixed | S2_seq | active_drift_cum_gap | 227.6569 ± 9.5577 (n=10) |
| DiscountedLinUCB_Fixed | S2_seq | clean_post_cum_gap | 361.1466 ± 8.8283 (n=10) |
| DiscountedLinUCB_Fixed | S2_seq | delta_cf_total | 87.9046 ± 11.6724 (n=10) |
| DiscountedLinUCB_Fixed | S2_seq | delta_cf_active_drift | 88.5074 ± 11.9758 (n=10) |
| DiscountedLinUCB_Fixed | S2_seq | delta_cf_clean_post | -0.6028 ± 5.9330 (n=10) |
| DiscountedLinUCB_Fixed | S2_seq | delta_cf_never_drifted_post | -0.4499 ± 6.0801 (n=10) |
| DiscountedLinUCB_Fixed | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | pre_drift_cum_gap | 215.1954 ± 11.3660 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | post_drift_cum_gap | 596.4624 ± 17.3761 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | active_drift_cum_gap | 596.4624 ± 17.3761 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | delta_cf_total | 95.5634 ± 13.0991 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | delta_cf_active_drift | 95.5634 ± 13.0991 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | pre_drift_cum_gap | 215.1954 ± 11.3660 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | post_drift_cum_gap | 572.2340 ± 13.8090 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | active_drift_cum_gap | 93.7824 ± 4.4100 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | clean_post_cum_gap | 406.4200 ± 12.1809 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | delta_cf_total | 71.3350 ± 11.5729 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | delta_cf_active_drift | 47.3576 ± 4.5896 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | delta_cf_clean_post | 4.5731 ± 7.6927 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | delta_cf_never_drifted_post | 4.5731 ± 7.6927 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | delta_cf_post_recovery | 19.4043 ± 6.4298 (n=10) |
| DiscountedLinUCB_Fixed | Recovery | post_recovery_cum_gap | 72.0316 ± 9.0964 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | pre_drift_cum_gap | 404.9872 ± 11.1030 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | post_drift_cum_gap | 1116.6578 ± 27.2498 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | active_drift_cum_gap | 431.0050 ± 15.9563 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | clean_post_cum_gap | 685.6527 ± 15.4760 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | delta_cf_total | 193.0336 ± 24.3461 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | delta_cf_active_drift | 188.5964 ± 15.1995 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | delta_cf_clean_post | 4.4372 ± 11.6110 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | delta_cf_never_drifted_post | 4.4372 ± 11.6110 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | rare_clean_mean_gap | 0.2746 ± 0.0092 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | pre_drift_cum_gap | 404.9872 ± 11.1030 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | post_drift_cum_gap | 924.2164 ± 22.5058 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | active_drift_cum_gap | 54.4423 ± 3.1882 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | clean_post_cum_gap | 869.7741 ± 20.8377 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | delta_cf_total | 0.5922 ± 9.5730 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | delta_cf_active_drift | 4.2252 ± 3.9745 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | delta_cf_clean_post | -3.6330 ± 9.1147 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | delta_cf_never_drifted_post | -3.6330 ± 9.1147 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| DiscountedLinUCB_Fixed | LT_drift | rare_clean_mean_gap | 0.2774 ± 0.0146 (n=10) |
| ParetoBanditStyle | S1_sev | pre_drift_cum_gap | 222.1761 ± 9.9858 (n=10) |
| ParetoBanditStyle | S1_sev | post_drift_cum_gap | 611.1682 ± 10.9953 (n=10) |
| ParetoBanditStyle | S1_sev | active_drift_cum_gap | 202.6291 ± 8.8125 (n=10) |
| ParetoBanditStyle | S1_sev | clean_post_cum_gap | 408.5391 ± 6.7086 (n=10) |
| ParetoBanditStyle | S1_sev | delta_cf_total | 101.0482 ± 10.7395 (n=10) |
| ParetoBanditStyle | S1_sev | delta_cf_active_drift | 101.1875 ± 9.3214 (n=10) |
| ParetoBanditStyle | S1_sev | delta_cf_clean_post | -0.1393 ± 9.7757 (n=10) |
| ParetoBanditStyle | S1_sev | delta_cf_never_drifted_post | -0.1393 ± 9.7757 (n=10) |
| ParetoBanditStyle | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ParetoBanditStyle | S1_unseen | pre_drift_cum_gap | 222.1761 ± 9.9858 (n=10) |
| ParetoBanditStyle | S1_unseen | post_drift_cum_gap | 556.7924 ± 13.7083 (n=10) |
| ParetoBanditStyle | S1_unseen | active_drift_cum_gap | 190.7261 ± 8.0082 (n=10) |
| ParetoBanditStyle | S1_unseen | clean_post_cum_gap | 366.0663 ± 10.0855 (n=10) |
| ParetoBanditStyle | S1_unseen | delta_cf_total | 46.6724 ± 10.6481 (n=10) |
| ParetoBanditStyle | S1_unseen | delta_cf_active_drift | 44.4977 ± 6.6660 (n=10) |
| ParetoBanditStyle | S1_unseen | delta_cf_clean_post | 2.1747 ± 5.6126 (n=10) |
| ParetoBanditStyle | S1_unseen | delta_cf_never_drifted_post | 2.1747 ± 5.6126 (n=10) |
| ParetoBanditStyle | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ParetoBanditStyle | S2_seq | pre_drift_cum_gap | 222.1761 ± 9.9858 (n=10) |
| ParetoBanditStyle | S2_seq | post_drift_cum_gap | 617.7831 ± 13.3249 (n=10) |
| ParetoBanditStyle | S2_seq | active_drift_cum_gap | 249.5450 ± 11.4540 (n=10) |
| ParetoBanditStyle | S2_seq | clean_post_cum_gap | 368.2382 ± 5.9370 (n=10) |
| ParetoBanditStyle | S2_seq | delta_cf_total | 107.6631 ± 15.0504 (n=10) |
| ParetoBanditStyle | S2_seq | delta_cf_active_drift | 109.0245 ± 11.4662 (n=10) |
| ParetoBanditStyle | S2_seq | delta_cf_clean_post | -1.3614 ± 10.4171 (n=10) |
| ParetoBanditStyle | S2_seq | delta_cf_never_drifted_post | -1.2174 ± 9.9445 (n=10) |
| ParetoBanditStyle | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ParetoBanditStyle | S3_global | pre_drift_cum_gap | 222.1761 ± 9.9858 (n=10) |
| ParetoBanditStyle | S3_global | post_drift_cum_gap | 664.3151 ± 13.4436 (n=10) |
| ParetoBanditStyle | S3_global | active_drift_cum_gap | 664.3151 ± 13.4436 (n=10) |
| ParetoBanditStyle | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| ParetoBanditStyle | S3_global | delta_cf_total | 154.1951 ± 11.7100 (n=10) |
| ParetoBanditStyle | S3_global | delta_cf_active_drift | 154.1951 ± 11.7100 (n=10) |
| ParetoBanditStyle | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| ParetoBanditStyle | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| ParetoBanditStyle | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ParetoBanditStyle | Recovery | pre_drift_cum_gap | 222.1761 ± 9.9858 (n=10) |
| ParetoBanditStyle | Recovery | post_drift_cum_gap | 593.7557 ± 11.0601 (n=10) |
| ParetoBanditStyle | Recovery | active_drift_cum_gap | 108.1755 ± 4.6827 (n=10) |
| ParetoBanditStyle | Recovery | clean_post_cum_gap | 413.5746 ± 9.0648 (n=10) |
| ParetoBanditStyle | Recovery | delta_cf_total | 83.6357 ± 10.8249 (n=10) |
| ParetoBanditStyle | Recovery | delta_cf_active_drift | 59.3560 ± 6.1215 (n=10) |
| ParetoBanditStyle | Recovery | delta_cf_clean_post | 4.8962 ± 8.7673 (n=10) |
| ParetoBanditStyle | Recovery | delta_cf_never_drifted_post | 4.8962 ± 8.7673 (n=10) |
| ParetoBanditStyle | Recovery | delta_cf_post_recovery | 19.3835 ± 4.5671 (n=10) |
| ParetoBanditStyle | Recovery | post_recovery_cum_gap | 72.0056 ± 6.3110 (n=10) |
| ParetoBanditStyle | LT_clean | pre_drift_cum_gap | 410.4398 ± 12.9517 (n=10) |
| ParetoBanditStyle | LT_clean | post_drift_cum_gap | 1139.5939 ± 23.8550 (n=10) |
| ParetoBanditStyle | LT_clean | active_drift_cum_gap | 456.0989 ± 16.1966 (n=10) |
| ParetoBanditStyle | LT_clean | clean_post_cum_gap | 683.4949 ± 18.6679 (n=10) |
| ParetoBanditStyle | LT_clean | delta_cf_total | 204.5680 ± 24.1421 (n=10) |
| ParetoBanditStyle | LT_clean | delta_cf_active_drift | 208.4713 ± 20.5561 (n=10) |
| ParetoBanditStyle | LT_clean | delta_cf_clean_post | -3.9033 ± 13.1304 (n=10) |
| ParetoBanditStyle | LT_clean | delta_cf_never_drifted_post | -3.9033 ± 13.1304 (n=10) |
| ParetoBanditStyle | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ParetoBanditStyle | LT_clean | rare_clean_mean_gap | 0.2738 ± 0.0115 (n=10) |
| ParetoBanditStyle | LT_drift | pre_drift_cum_gap | 410.4398 ± 12.9517 (n=10) |
| ParetoBanditStyle | LT_drift | post_drift_cum_gap | 939.8579 ± 16.9136 (n=10) |
| ParetoBanditStyle | LT_drift | active_drift_cum_gap | 57.4079 ± 4.8023 (n=10) |
| ParetoBanditStyle | LT_drift | clean_post_cum_gap | 882.4500 ± 16.5754 (n=10) |
| ParetoBanditStyle | LT_drift | delta_cf_total | 4.8320 ± 11.9051 (n=10) |
| ParetoBanditStyle | LT_drift | delta_cf_active_drift | 11.5336 ± 5.1554 (n=10) |
| ParetoBanditStyle | LT_drift | delta_cf_clean_post | -6.7016 ± 11.3183 (n=10) |
| ParetoBanditStyle | LT_drift | delta_cf_never_drifted_post | -6.7016 ± 11.3183 (n=10) |
| ParetoBanditStyle | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| ParetoBanditStyle | LT_drift | rare_clean_mean_gap | 0.2825 ± 0.0109 (n=10) |
| dLinUCB_MultiSlave | S1_sev | pre_drift_cum_gap | 222.7170 ± 12.5448 (n=10) |
| dLinUCB_MultiSlave | S1_sev | post_drift_cum_gap | 598.9972 ± 17.5689 (n=10) |
| dLinUCB_MultiSlave | S1_sev | active_drift_cum_gap | 178.5218 ± 8.3976 (n=10) |
| dLinUCB_MultiSlave | S1_sev | clean_post_cum_gap | 420.4754 ± 12.7606 (n=10) |
| dLinUCB_MultiSlave | S1_sev | delta_cf_total | 83.1822 ± 31.2825 (n=10) |
| dLinUCB_MultiSlave | S1_sev | delta_cf_active_drift | 68.4513 ± 23.1876 (n=10) |
| dLinUCB_MultiSlave | S1_sev | delta_cf_clean_post | 14.7309 ± 13.8684 (n=10) |
| dLinUCB_MultiSlave | S1_sev | delta_cf_never_drifted_post | 14.7309 ± 13.8684 (n=10) |
| dLinUCB_MultiSlave | S1_sev | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| dLinUCB_MultiSlave | S1_unseen | pre_drift_cum_gap | 222.7170 ± 12.5448 (n=10) |
| dLinUCB_MultiSlave | S1_unseen | post_drift_cum_gap | 588.1754 ± 42.3305 (n=10) |
| dLinUCB_MultiSlave | S1_unseen | active_drift_cum_gap | 171.9851 ± 13.0468 (n=10) |
| dLinUCB_MultiSlave | S1_unseen | clean_post_cum_gap | 416.1904 ± 37.8622 (n=10) |
| dLinUCB_MultiSlave | S1_unseen | delta_cf_total | 72.3605 ± 31.1935 (n=10) |
| dLinUCB_MultiSlave | S1_unseen | delta_cf_active_drift | 32.9064 ± 11.0760 (n=10) |
| dLinUCB_MultiSlave | S1_unseen | delta_cf_clean_post | 39.4541 ± 34.9178 (n=10) |
| dLinUCB_MultiSlave | S1_unseen | delta_cf_never_drifted_post | 39.4541 ± 34.9178 (n=10) |
| dLinUCB_MultiSlave | S1_unseen | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| dLinUCB_MultiSlave | S2_seq | pre_drift_cum_gap | 222.7170 ± 12.5448 (n=10) |
| dLinUCB_MultiSlave | S2_seq | post_drift_cum_gap | 618.5405 ± 21.3749 (n=10) |
| dLinUCB_MultiSlave | S2_seq | active_drift_cum_gap | 233.3677 ± 15.5947 (n=10) |
| dLinUCB_MultiSlave | S2_seq | clean_post_cum_gap | 385.1728 ± 12.2317 (n=10) |
| dLinUCB_MultiSlave | S2_seq | delta_cf_total | 102.7256 ± 39.4100 (n=10) |
| dLinUCB_MultiSlave | S2_seq | delta_cf_active_drift | 83.5309 ± 28.0244 (n=10) |
| dLinUCB_MultiSlave | S2_seq | delta_cf_clean_post | 19.1947 ± 16.0618 (n=10) |
| dLinUCB_MultiSlave | S2_seq | delta_cf_never_drifted_post | 18.8483 ± 15.8286 (n=10) |
| dLinUCB_MultiSlave | S2_seq | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| dLinUCB_MultiSlave | S3_global | pre_drift_cum_gap | 222.7170 ± 12.5448 (n=10) |
| dLinUCB_MultiSlave | S3_global | post_drift_cum_gap | 601.2110 ± 22.4812 (n=10) |
| dLinUCB_MultiSlave | S3_global | active_drift_cum_gap | 601.2110 ± 22.4812 (n=10) |
| dLinUCB_MultiSlave | S3_global | clean_post_cum_gap | 0.0000 ± 0.0000 (n=10) |
| dLinUCB_MultiSlave | S3_global | delta_cf_total | 85.3961 ± 37.2779 (n=10) |
| dLinUCB_MultiSlave | S3_global | delta_cf_active_drift | 85.3961 ± 37.2779 (n=10) |
| dLinUCB_MultiSlave | S3_global | delta_cf_clean_post | 0.0000 ± 0.0000 (n=10) |
| dLinUCB_MultiSlave | S3_global | delta_cf_never_drifted_post | 0.0000 ± 0.0000 (n=10) |
| dLinUCB_MultiSlave | S3_global | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| dLinUCB_MultiSlave | Recovery | pre_drift_cum_gap | 222.7170 ± 12.5448 (n=10) |
| dLinUCB_MultiSlave | Recovery | post_drift_cum_gap | 601.7437 ± 28.4161 (n=10) |
| dLinUCB_MultiSlave | Recovery | active_drift_cum_gap | 86.9476 ± 6.6586 (n=10) |
| dLinUCB_MultiSlave | Recovery | clean_post_cum_gap | 426.0901 ± 14.4907 (n=10) |
| dLinUCB_MultiSlave | Recovery | delta_cf_total | 85.9288 ± 42.4320 (n=10) |
| dLinUCB_MultiSlave | Recovery | delta_cf_active_drift | 33.9395 ± 12.7207 (n=10) |
| dLinUCB_MultiSlave | Recovery | delta_cf_clean_post | 20.3456 ± 17.7145 (n=10) |
| dLinUCB_MultiSlave | Recovery | delta_cf_never_drifted_post | 20.3456 ± 17.7145 (n=10) |
| dLinUCB_MultiSlave | Recovery | delta_cf_post_recovery | 31.6437 ± 17.7272 (n=10) |
| dLinUCB_MultiSlave | Recovery | post_recovery_cum_gap | 88.7060 ± 12.4704 (n=10) |
| dLinUCB_MultiSlave | LT_clean | pre_drift_cum_gap | 417.5857 ± 17.9673 (n=10) |
| dLinUCB_MultiSlave | LT_clean | post_drift_cum_gap | 1216.1313 ± 39.4124 (n=10) |
| dLinUCB_MultiSlave | LT_clean | active_drift_cum_gap | 454.9755 ± 22.4186 (n=10) |
| dLinUCB_MultiSlave | LT_clean | clean_post_cum_gap | 761.1558 ± 29.3723 (n=10) |
| dLinUCB_MultiSlave | LT_clean | delta_cf_total | 77.1124 ± 91.1992 (n=10) |
| dLinUCB_MultiSlave | LT_clean | delta_cf_active_drift | 63.7701 ± 68.0010 (n=10) |
| dLinUCB_MultiSlave | LT_clean | delta_cf_clean_post | 13.3423 ± 31.5911 (n=10) |
| dLinUCB_MultiSlave | LT_clean | delta_cf_never_drifted_post | 13.3423 ± 31.5911 (n=10) |
| dLinUCB_MultiSlave | LT_clean | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| dLinUCB_MultiSlave | LT_clean | rare_clean_mean_gap | 0.2968 ± 0.0162 (n=10) |
| dLinUCB_MultiSlave | LT_drift | pre_drift_cum_gap | 417.5857 ± 17.9673 (n=10) |
| dLinUCB_MultiSlave | LT_drift | post_drift_cum_gap | 1153.1803 ± 67.8800 (n=10) |
| dLinUCB_MultiSlave | LT_drift | active_drift_cum_gap | 57.3822 ± 6.2193 (n=10) |
| dLinUCB_MultiSlave | LT_drift | clean_post_cum_gap | 1095.7981 ± 70.3475 (n=10) |
| dLinUCB_MultiSlave | LT_drift | delta_cf_total | 14.1613 ± 66.0316 (n=10) |
| dLinUCB_MultiSlave | LT_drift | delta_cf_active_drift | 5.4511 ± 6.5565 (n=10) |
| dLinUCB_MultiSlave | LT_drift | delta_cf_clean_post | 8.7103 ± 62.0085 (n=10) |
| dLinUCB_MultiSlave | LT_drift | delta_cf_never_drifted_post | 8.7103 ± 62.0085 (n=10) |
| dLinUCB_MultiSlave | LT_drift | delta_cf_post_recovery | 0.0000 ± 0.0000 (n=10) |
| dLinUCB_MultiSlave | LT_drift | rare_clean_mean_gap | 0.2886 ± 0.0168 (n=10) |

## 表 3 — 预注册及探索性配对检验

### H1_localized_drift_macro

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | RL_Decay_kNN | Stationary_kNN | cum_gap | -30.1740 ± 4.0513 | 10.0000 | 4.096e-08 | 0.0020 | 3.277e-07 | 是 |
| S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -16.9560 ± 9.6119 | 10.0000 | 0.0032 | 0.0098 | 0.0158 | 是 |
| S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -20.6190 ± 7.8999 | 10.0000 | 0.0002279 | 0.0020 | 0.0014 | 是 |
| S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 0.2698 ± 5.3726 | 10.0000 | 0.9120 | 0.7695 | 1.0000 | 否 |
| S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 1.5678 ± 6.0516 | 10.0000 | 0.5722 | 0.6250 | 1.0000 | 否 |
| S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 5.2432 ± 3.4626 | 10.0000 | 0.0076 | 0.0195 | 0.0227 | 是 |
| S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -21.8021 ± 12.6564 | 10.0000 | 0.0036 | 0.0059 | 0.0158 | 是 |
| S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -48.8501 ± 16.0327 | 10.0000 | 7.126e-05 | 0.0020 | 0.0004988 | 是 |

### H2_rare_clean_collateral

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LT_clean | RL_Decay_kNN | ModelClock_kNN_drift | rare_clean_mean_gap | -0.0111 ± 0.0098 | 10.0000 | 0.0306 | 0.0488 | 0.0843 | 否 |
| LT_clean | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | rare_clean_mean_gap | -0.0077 ± 0.0082 | 10.0000 | 0.0628 | 0.1055 | 0.0843 | 否 |
| LT_clean | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | rare_clean_mean_gap | -0.0112 ± 0.0091 | 10.0000 | 0.0217 | 0.0371 | 0.0843 | 否 |
| LT_clean | RL_Decay_kNN | DiscountedLinUCB_Fixed | rare_clean_mean_gap | -0.0226 ± 0.0144 | 10.0000 | 0.0061 | 0.0098 | 0.0306 | 是 |
| LT_clean | RL_Decay_kNN | ParetoBanditStyle | rare_clean_mean_gap | -0.0219 ± 0.0178 | 10.0000 | 0.0211 | 0.0488 | 0.0843 | 否 |

### H3_regime_boundary_locality_vs_global

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1_sev | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 3.6122 ± 5.6087 | 10.0000 | 0.1791 | 0.1602 | 0.3583 | 否 |
| S1_sev | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 4.2035 ± 8.1413 | 10.0000 | 0.2728 | 0.3750 | 0.3583 | 否 |
| S3_global | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 15.1107 ± 8.1959 | 10.0000 | 0.0024 | 0.0020 | 0.0072 | 是 |
| S3_global | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 24.9483 ± 9.4721 | 10.0000 | 0.0002132 | 0.0020 | 0.0008526 | 是 |

### 探索性逐流比较

每个流独立进行 8 比较 Holm 调整；没有全部 88 比较的确认性 FWER 声明。

#### S0

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | RL_Decay_kNN | Stationary_kNN | cum_gap | 0.1558 ± 0.6854 | 10.0000 | 0.6195 | 0.8438 | 1.0000 | 否 |
| S0 | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -11.0784 ± 4.5872 | 10.0000 | 0.0003987 | 0.0020 | 0.0032 | 是 |
| S0 | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -21.7371 ± 9.9860 | 10.0000 | 0.0008199 | 0.0020 | 0.0057 | 是 |
| S0 | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 1.7636 ± 2.6153 | 10.0000 | 0.1615 | 0.0312 | 0.6460 | 否 |
| S0 | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 1.2596 ± 3.3192 | 10.0000 | 0.4129 | 0.6875 | 1.0000 | 否 |
| S0 | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 0.9897 ± 2.9062 | 10.0000 | 0.4608 | 1.0000 | 1.0000 | 否 |
| S0 | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -14.2074 ± 14.3094 | 10.0000 | 0.0513 | 0.0488 | 0.2567 | 否 |
| S0 | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -30.4091 ± 15.2910 | 10.0000 | 0.0015 | 0.0020 | 0.0089 | 是 |

#### S0_mix

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0_mix | RL_Decay_kNN | Stationary_kNN | cum_gap | -1.7676 ± 2.7014 | 10.0000 | 0.1730 | 0.2324 | 0.6918 | 否 |
| S0_mix | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -20.4922 ± 5.7509 | 10.0000 | 2.084e-05 | 0.0020 | 0.0001459 | 是 |
| S0_mix | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -20.7664 ± 6.5975 | 10.0000 | 5.542e-05 | 0.0020 | 0.0003325 | 是 |
| S0_mix | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -2.3393 ± 4.0057 | 10.0000 | 0.2191 | 0.4316 | 0.6918 | 否 |
| S0_mix | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | -2.2437 ± 4.2399 | 10.0000 | 0.2618 | 0.3223 | 0.6918 | 否 |
| S0_mix | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | -1.6676 ± 4.0729 | 10.0000 | 0.3785 | 0.7695 | 0.6918 | 否 |
| S0_mix | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -34.0933 ± 14.8676 | 10.0000 | 0.0005736 | 0.0020 | 0.0029 | 是 |
| S0_mix | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -52.0333 ± 10.3072 | 10.0000 | 1.173e-06 | 0.0020 | 9.383e-06 | 是 |

#### S1_sev

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1_sev | RL_Decay_kNN | Stationary_kNN | cum_gap | -28.0867 ± 9.3223 | 10.0000 | 7.768e-05 | 0.0020 | 0.0006215 | 是 |
| S1_sev | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -16.6584 ± 14.0332 | 10.0000 | 0.0250 | 0.0195 | 0.1249 | 否 |
| S1_sev | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -19.9905 ± 12.4183 | 10.0000 | 0.0054 | 0.0059 | 0.0323 | 是 |
| S1_sev | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 3.6122 ± 5.6087 | 10.0000 | 0.1791 | 0.1602 | 0.3583 | 否 |
| S1_sev | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 4.2035 ± 8.1413 | 10.0000 | 0.2728 | 0.3750 | 0.3583 | 否 |
| S1_sev | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 5.9825 ± 6.8116 | 10.0000 | 0.0782 | 0.0645 | 0.3128 | 否 |
| S1_sev | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -16.4036 ± 20.4918 | 10.0000 | 0.1036 | 0.4922 | 0.3128 | 否 |
| S1_sev | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -44.7291 ± 22.5151 | 10.0000 | 0.0015 | 0.0020 | 0.0105 | 是 |

#### S1_mod

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1_mod | RL_Decay_kNN | Stationary_kNN | cum_gap | 2.4841 ± 1.5834 | 10.0000 | 0.0062 | 0.0078 | 0.0373 | 是 |
| S1_mod | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -18.2276 ± 10.6052 | 10.0000 | 0.0037 | 0.0098 | 0.0258 | 是 |
| S1_mod | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -21.7117 ± 12.0279 | 10.0000 | 0.0027 | 0.0098 | 0.0220 | 是 |
| S1_mod | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 0.4353 ± 5.8064 | 10.0000 | 0.8691 | 1.0000 | 1.0000 | 否 |
| S1_mod | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | -4.0789 ± 7.0581 | 10.0000 | 0.2235 | 0.1289 | 0.6706 | 否 |
| S1_mod | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | -0.6009 ± 2.4727 | 10.0000 | 0.5959 | 0.6523 | 1.0000 | 否 |
| S1_mod | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -12.9667 ± 16.3362 | 10.0000 | 0.1061 | 0.1309 | 0.4245 | 否 |
| S1_mod | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -29.6198 ± 19.8174 | 10.0000 | 0.0081 | 0.0137 | 0.0406 | 是 |

#### S1_unseen

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1_unseen | RL_Decay_kNN | Stationary_kNN | cum_gap | -18.7646 ± 3.7627 | 10.0000 | 1.301e-06 | 0.0020 | 1.041e-05 | 是 |
| S1_unseen | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -16.1283 ± 9.8478 | 10.0000 | 0.0049 | 0.0039 | 0.0244 | 是 |
| S1_unseen | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -20.7336 ± 6.6148 | 10.0000 | 5.726e-05 | 0.0020 | 0.0004008 | 是 |
| S1_unseen | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 3.3202 ± 6.2041 | 10.0000 | 0.2569 | 0.2324 | 0.3978 | 否 |
| S1_unseen | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 3.2049 ± 5.2278 | 10.0000 | 0.1989 | 0.2324 | 0.3978 | 否 |
| S1_unseen | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 6.4082 ± 4.3466 | 10.0000 | 0.0087 | 0.0020 | 0.0349 | 是 |
| S1_unseen | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -12.7358 ± 12.9817 | 10.0000 | 0.0536 | 0.0645 | 0.1609 | 否 |
| S1_unseen | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -38.6481 ± 19.1097 | 10.0000 | 0.0013 | 0.0020 | 0.0080 | 是 |

#### S2_seq

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2_seq | RL_Decay_kNN | Stationary_kNN | cum_gap | -38.4820 ± 10.8858 | 10.0000 | 2.22e-05 | 0.0020 | 0.0001776 | 是 |
| S2_seq | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -12.6367 ± 13.1930 | 10.0000 | 0.0584 | 0.0645 | 0.2921 | 否 |
| S2_seq | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -16.9419 ± 9.9302 | 10.0000 | 0.0039 | 0.0098 | 0.0231 | 是 |
| S2_seq | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -0.5874 ± 11.7032 | 10.0000 | 0.9121 | 0.9219 | 1.0000 | 否 |
| S2_seq | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 3.7114 ± 12.2234 | 10.0000 | 0.5095 | 0.5566 | 1.0000 | 否 |
| S2_seq | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 3.3718 ± 3.8360 | 10.0000 | 0.0780 | 0.1055 | 0.3120 | 否 |
| S2_seq | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -11.2158 ± 16.5954 | 10.0000 | 0.1607 | 0.1934 | 0.4820 | 否 |
| S2_seq | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -47.1761 ± 21.2309 | 10.0000 | 0.0007126 | 0.0020 | 0.0050 | 是 |

#### S3_global

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S3_global | RL_Decay_kNN | Stationary_kNN | cum_gap | -57.0311 ± 13.3185 | 10.0000 | 4.661e-06 | 0.0020 | 3.728e-05 | 是 |
| S3_global | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -7.7039 ± 15.6555 | 10.0000 | 0.2945 | 0.3223 | 0.5075 | 否 |
| S3_global | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -27.3215 ± 12.7153 | 10.0000 | 0.000895 | 0.0020 | 0.0045 | 是 |
| S3_global | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 15.1107 ± 8.1959 | 10.0000 | 0.0024 | 0.0020 | 0.0096 | 是 |
| S3_global | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 24.9483 ± 9.4721 | 10.0000 | 0.0002132 | 0.0020 | 0.0013 | 是 |
| S3_global | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 11.4303 ± 6.5731 | 10.0000 | 0.0034 | 0.0039 | 0.0103 | 是 |
| S3_global | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | 11.8905 ± 22.0607 | 10.0000 | 0.2537 | 0.3223 | 0.5075 | 否 |
| S3_global | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -62.9429 ± 22.1388 | 10.0000 | 0.0001207 | 0.0020 | 0.000845 | 是 |

#### Recovery

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Recovery | RL_Decay_kNN | Stationary_kNN | cum_gap | -5.3348 ± 6.5216 | 10.0000 | 0.0973 | 0.0840 | 0.4822 | 否 |
| Recovery | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -10.9741 ± 11.7227 | 10.0000 | 0.0633 | 0.0840 | 0.3796 | 否 |
| Recovery | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -18.4866 ± 10.5313 | 10.0000 | 0.0032 | 0.0039 | 0.0227 | 是 |
| Recovery | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 4.8468 ± 5.9079 | 10.0000 | 0.0964 | 0.1055 | 0.4822 | 否 |
| Recovery | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 4.5665 ± 9.7010 | 10.0000 | 0.3147 | 0.4316 | 0.9440 | 否 |
| Recovery | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 1.8370 ± 6.6060 | 10.0000 | 0.5449 | 0.5566 | 0.9440 | 否 |
| Recovery | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -7.4927 ± 20.1737 | 10.0000 | 0.4226 | 0.3750 | 0.9440 | 否 |
| Recovery | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -35.9951 ± 19.2004 | 10.0000 | 0.0022 | 0.0039 | 0.0174 | 是 |

#### LT_S0

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LT_S0 | RL_Decay_kNN | Stationary_kNN | cum_gap | -1.6283 ± 5.5099 | 10.0000 | 0.5206 | 0.6250 | 1.0000 | 否 |
| LT_S0 | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -31.9311 ± 21.6198 | 10.0000 | 0.0086 | 0.0098 | 0.0462 | 是 |
| LT_S0 | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -33.4217 ± 22.1458 | 10.0000 | 0.0077 | 0.0195 | 0.0462 | 是 |
| LT_S0 | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -0.4470 ± 8.2709 | 10.0000 | 0.9054 | 0.5566 | 1.0000 | 否 |
| LT_S0 | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | -10.1155 ± 14.3368 | 10.0000 | 0.1449 | 0.1055 | 0.4348 | 否 |
| LT_S0 | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | -9.8937 ± 7.1267 | 10.0000 | 0.0119 | 0.0059 | 0.0477 | 是 |
| LT_S0 | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -49.2805 ± 27.8811 | 10.0000 | 0.0031 | 0.0020 | 0.0218 | 是 |
| LT_S0 | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -66.1348 ± 23.2086 | 10.0000 | 0.0001187 | 0.0020 | 0.0009493 | 是 |

#### LT_clean

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LT_clean | RL_Decay_kNN | Stationary_kNN | cum_gap | -68.0208 ± 13.8428 | 10.0000 | 1.474e-06 | 0.0020 | 1.179e-05 | 是 |
| LT_clean | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -21.1291 ± 29.6008 | 10.0000 | 0.1408 | 0.1602 | 0.4225 | 否 |
| LT_clean | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -23.7170 ± 20.5220 | 10.0000 | 0.0281 | 0.0371 | 0.1404 | 否 |
| LT_clean | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -5.4312 ± 13.8553 | 10.0000 | 0.3983 | 0.3750 | 0.7966 | 否 |
| LT_clean | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | 0.7983 ± 13.7790 | 10.0000 | 0.8986 | 0.9219 | 0.8986 | 否 |
| LT_clean | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 11.0545 ± 11.4801 | 10.0000 | 0.0573 | 0.1055 | 0.2293 | 否 |
| LT_clean | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -55.6886 ± 31.7253 | 10.0000 | 0.0033 | 0.0020 | 0.0195 | 是 |
| LT_clean | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -84.0773 ± 23.9980 | 10.0000 | 2.385e-05 | 0.0020 | 0.000167 | 是 |

#### LT_drift

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LT_drift | RL_Decay_kNN | Stationary_kNN | cum_gap | -1.2901 ± 6.6784 | 10.0000 | 0.6724 | 0.7695 | 1.0000 | 否 |
| LT_drift | RL_Decay_kNN | ModelClock_kNN_drift | cum_gap | -19.6175 ± 19.3344 | 10.0000 | 0.0474 | 0.0273 | 0.2368 | 否 |
| LT_drift | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -34.1201 ± 20.8793 | 10.0000 | 0.0049 | 0.0137 | 0.0346 | 是 |
| LT_drift | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -1.7015 ± 7.4690 | 10.0000 | 0.6187 | 0.5566 | 1.0000 | 否 |
| LT_drift | RL_Decay_kNN | GlobalTrig_GlobalDec_dev | cum_gap | -5.4808 ± 18.4388 | 10.0000 | 0.5182 | 0.6250 | 1.0000 | 否 |
| LT_drift | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | -5.5649 ± 6.2344 | 10.0000 | 0.0742 | 0.0840 | 0.2969 | 否 |
| LT_drift | RL_Decay_kNN | DiscountedLinUCB_Fixed | cum_gap | -40.8203 ± 28.2843 | 10.0000 | 0.0098 | 0.0137 | 0.0586 | 否 |
| LT_drift | RL_Decay_kNN | ParetoBanditStyle | cum_gap | -61.9144 ± 23.3496 | 10.0000 | 0.0002029 | 0.0039 | 0.0016 | 是 |

### 探索性跨场景交互

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1_sev,S3_global | (RL_Decay_kNN-GlobalTrig_GlobalDec_matched)@S1_sev | (RL_Decay_kNN-GlobalTrig_GlobalDec_matched)@S3_global | cross_scenario_cum_gap_interaction | -11.4985 ± 9.3346 | 10.0000 | 0.0212 | 0.0371 | 0.0212 | 是 |
| S1_sev,S3_global | (RL_Decay_kNN-GlobalTrig_GlobalDec_dev)@S1_sev | (RL_Decay_kNN-GlobalTrig_GlobalDec_dev)@S3_global | cross_scenario_cum_gap_interaction | -20.7448 ± 8.5154 | 10.0000 | 0.0003748 | 0.0020 | 0.0007497 | 是 |

### 探索性 factorial 比较（原始 p）

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -12.8420 ± 4.7382 | 10.0000 | 0.0001726 | 0.0020 | NA | NA |
| S0 | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -21.7371 ± 9.9860 | 10.0000 | 0.0008199 | 0.0020 | NA | NA |
| S0 | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 0.9897 ± 2.9062 | 10.0000 | 0.4608 | 1.0000 | NA | NA |
| S0 | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 10.6587 ± 8.4806 | 10.0000 | 0.0193 | 0.0273 | NA | NA |
| S0 | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 1.7636 ± 2.6153 | 10.0000 | 0.1615 | 0.0312 | NA | NA |
| S0 | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -8.8951 ± 9.6968 | 10.0000 | 0.0678 | 0.0840 | NA | NA |
| S0_mix | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -18.1530 ± 8.0955 | 10.0000 | 0.0006696 | 0.0020 | NA | NA |
| S0_mix | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -20.7664 ± 6.5975 | 10.0000 | 5.542e-05 | 0.0020 | NA | NA |
| S0_mix | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | -1.6676 ± 4.0729 | 10.0000 | 0.3785 | 0.7695 | NA | NA |
| S0_mix | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 0.2742 ± 7.6241 | 10.0000 | 0.9369 | 1.0000 | NA | NA |
| S0_mix | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -2.3393 ± 4.0057 | 10.0000 | 0.2191 | 0.4316 | NA | NA |
| S0_mix | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -2.6135 ± 9.0852 | 10.0000 | 0.5315 | 0.5566 | NA | NA |
| S1_sev | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -20.2706 ± 12.3722 | 10.0000 | 0.0049 | 0.0098 | NA | NA |
| S1_sev | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -19.9905 ± 12.4183 | 10.0000 | 0.0054 | 0.0059 | NA | NA |
| S1_sev | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 5.9825 ± 6.8116 | 10.0000 | 0.0782 | 0.0645 | NA | NA |
| S1_sev | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 3.3321 ± 11.0321 | 10.0000 | 0.5116 | 0.5566 | NA | NA |
| S1_sev | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 3.6122 ± 5.6087 | 10.0000 | 0.1791 | 0.1602 | NA | NA |
| S1_sev | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | 0.2801 ± 12.8633 | 10.0000 | 0.9618 | 0.7695 | NA | NA |
| S1_mod | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -18.6629 ± 11.7092 | 10.0000 | 0.0057 | 0.0098 | NA | NA |
| S1_mod | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -21.7117 ± 12.0279 | 10.0000 | 0.0027 | 0.0098 | NA | NA |
| S1_mod | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | -0.6009 ± 2.4727 | 10.0000 | 0.5959 | 0.6523 | NA | NA |
| S1_mod | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 3.4841 ± 11.3393 | 10.0000 | 0.5046 | 0.3223 | NA | NA |
| S1_mod | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 0.4353 ± 5.8064 | 10.0000 | 0.8691 | 1.0000 | NA | NA |
| S1_mod | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -3.0488 ± 14.4863 | 10.0000 | 0.6453 | 0.2754 | NA | NA |
| S1_unseen | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -19.4486 ± 12.2407 | 10.0000 | 0.0058 | 0.0137 | NA | NA |
| S1_unseen | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -20.7336 ± 6.6148 | 10.0000 | 5.726e-05 | 0.0020 | NA | NA |
| S1_unseen | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 6.4082 ± 4.3466 | 10.0000 | 0.0087 | 0.0020 | NA | NA |
| S1_unseen | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 4.6053 ± 11.0376 | 10.0000 | 0.3699 | 0.3750 | NA | NA |
| S1_unseen | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 3.3202 ± 6.2041 | 10.0000 | 0.2569 | 0.2324 | NA | NA |
| S1_unseen | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -1.2851 ± 13.5553 | 10.0000 | 0.8350 | 0.9219 | NA | NA |
| S2_seq | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -12.0493 ± 9.3171 | 10.0000 | 0.0169 | 0.0195 | NA | NA |
| S2_seq | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -16.9419 ± 9.9302 | 10.0000 | 0.0039 | 0.0098 | NA | NA |
| S2_seq | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 3.3718 ± 3.8360 | 10.0000 | 0.0780 | 0.1055 | NA | NA |
| S2_seq | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 4.3052 ± 7.9279 | 10.0000 | 0.2504 | 0.2754 | NA | NA |
| S2_seq | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -0.5874 ± 11.7032 | 10.0000 | 0.9121 | 0.9219 | NA | NA |
| S2_seq | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -4.8926 ± 10.9017 | 10.0000 | 0.3365 | 0.2324 | NA | NA |
| S3_global | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -22.8146 ± 16.0162 | 10.0000 | 0.0104 | 0.0195 | NA | NA |
| S3_global | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -27.3215 ± 12.7153 | 10.0000 | 0.000895 | 0.0020 | NA | NA |
| S3_global | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 11.4303 ± 6.5731 | 10.0000 | 0.0034 | 0.0039 | NA | NA |
| S3_global | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 19.6176 ± 13.2492 | 10.0000 | 0.0085 | 0.0137 | NA | NA |
| S3_global | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 15.1107 ± 8.1959 | 10.0000 | 0.0024 | 0.0020 | NA | NA |
| S3_global | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -4.5069 ± 16.3675 | 10.0000 | 0.5488 | 0.5566 | NA | NA |
| Recovery | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -15.8209 ± 10.5177 | 10.0000 | 0.0078 | 0.0098 | NA | NA |
| Recovery | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -18.4866 ± 10.5313 | 10.0000 | 0.0032 | 0.0039 | NA | NA |
| Recovery | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 1.8370 ± 6.6060 | 10.0000 | 0.5449 | 0.5566 | NA | NA |
| Recovery | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 7.5126 ± 7.5807 | 10.0000 | 0.0517 | 0.0371 | NA | NA |
| Recovery | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 4.8468 ± 5.9079 | 10.0000 | 0.0964 | 0.1055 | NA | NA |
| Recovery | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -2.6658 ± 9.5385 | 10.0000 | 0.5430 | 0.9219 | NA | NA |
| LT_S0 | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -31.4841 ± 18.6584 | 10.0000 | 0.0041 | 0.0059 | NA | NA |
| LT_S0 | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -33.4217 ± 22.1458 | 10.0000 | 0.0077 | 0.0195 | NA | NA |
| LT_S0 | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | -9.8937 ± 7.1267 | 10.0000 | 0.0119 | 0.0059 | NA | NA |
| LT_S0 | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 1.4906 ± 17.3980 | 10.0000 | 0.8506 | 0.3223 | NA | NA |
| LT_S0 | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -0.4470 ± 8.2709 | 10.0000 | 0.9054 | 0.5566 | NA | NA |
| LT_S0 | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -1.9376 ± 18.3011 | 10.0000 | 0.8161 | 0.6250 | NA | NA |
| LT_clean | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -15.6978 ± 25.5341 | 10.0000 | 0.1977 | 0.1934 | NA | NA |
| LT_clean | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -23.7170 ± 20.5220 | 10.0000 | 0.0281 | 0.0371 | NA | NA |
| LT_clean | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 11.0545 ± 11.4801 | 10.0000 | 0.0573 | 0.1055 | NA | NA |
| LT_clean | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 2.5879 ± 22.2993 | 10.0000 | 0.7988 | 0.5566 | NA | NA |
| LT_clean | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -5.4312 ± 13.8553 | 10.0000 | 0.3983 | 0.3750 | NA | NA |
| LT_clean | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -8.0191 ± 25.5701 | 10.0000 | 0.4960 | 0.5566 | NA | NA |
| LT_drift | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -17.9160 ± 18.3689 | 10.0000 | 0.0548 | 0.0488 | NA | NA |
| LT_drift | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -34.1201 ± 20.8793 | 10.0000 | 0.0049 | 0.0137 | NA | NA |
| LT_drift | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | -5.5649 ± 6.2344 | 10.0000 | 0.0742 | 0.0840 | NA | NA |
| LT_drift | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 14.5026 ± 18.0841 | 10.0000 | 0.1031 | 0.1309 | NA | NA |
| LT_drift | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -1.7015 ± 7.4690 | 10.0000 | 0.6187 | 0.5566 | NA | NA |
| LT_drift | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -16.2041 ± 19.6261 | 10.0000 | 0.0946 | 0.1309 | NA | NA |

## 表 4 — 2×2 因子与六轴机制消融

该 2×2 是冻结配置下的操作性比较；周期性与触发式方法的衰减强度/时序不同，不能解释成隔离全部参数的纯因果实验。

### 2×2 比较

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -12.8420 ± 4.7382 | 10.0000 | 0.0001726 | 0.0020 | NA | NA |
| S0 | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -21.7371 ± 9.9860 | 10.0000 | 0.0008199 | 0.0020 | NA | NA |
| S0 | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 0.9897 ± 2.9062 | 10.0000 | 0.4608 | 1.0000 | NA | NA |
| S0 | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 10.6587 ± 8.4806 | 10.0000 | 0.0193 | 0.0273 | NA | NA |
| S0 | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 1.7636 ± 2.6153 | 10.0000 | 0.1615 | 0.0312 | NA | NA |
| S0 | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -8.8951 ± 9.6968 | 10.0000 | 0.0678 | 0.0840 | NA | NA |
| S1_sev | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -20.2706 ± 12.3722 | 10.0000 | 0.0049 | 0.0098 | NA | NA |
| S1_sev | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -19.9905 ± 12.4183 | 10.0000 | 0.0054 | 0.0059 | NA | NA |
| S1_sev | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 5.9825 ± 6.8116 | 10.0000 | 0.0782 | 0.0645 | NA | NA |
| S1_sev | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 3.3321 ± 11.0321 | 10.0000 | 0.5116 | 0.5566 | NA | NA |
| S1_sev | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 3.6122 ± 5.6087 | 10.0000 | 0.1791 | 0.1602 | NA | NA |
| S1_sev | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | 0.2801 ± 12.8633 | 10.0000 | 0.9618 | 0.7695 | NA | NA |
| S3_global | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -22.8146 ± 16.0162 | 10.0000 | 0.0104 | 0.0195 | NA | NA |
| S3_global | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -27.3215 ± 12.7153 | 10.0000 | 0.000895 | 0.0020 | NA | NA |
| S3_global | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 11.4303 ± 6.5731 | 10.0000 | 0.0034 | 0.0039 | NA | NA |
| S3_global | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 19.6176 ± 13.2492 | 10.0000 | 0.0085 | 0.0137 | NA | NA |
| S3_global | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | 15.1107 ± 8.1959 | 10.0000 | 0.0024 | 0.0020 | NA | NA |
| S3_global | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -4.5069 ± 16.3675 | 10.0000 | 0.5488 | 0.5566 | NA | NA |
| LT_S0 | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -31.4841 ± 18.6584 | 10.0000 | 0.0041 | 0.0059 | NA | NA |
| LT_S0 | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -33.4217 ± 22.1458 | 10.0000 | 0.0077 | 0.0195 | NA | NA |
| LT_S0 | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | -9.8937 ± 7.1267 | 10.0000 | 0.0119 | 0.0059 | NA | NA |
| LT_S0 | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 1.4906 ± 17.3980 | 10.0000 | 0.8506 | 0.3223 | NA | NA |
| LT_S0 | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -0.4470 ± 8.2709 | 10.0000 | 0.9054 | 0.5566 | NA | NA |
| LT_S0 | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -1.9376 ± 18.3011 | 10.0000 | 0.8161 | 0.6250 | NA | NA |
| LT_clean | GlobalTrig_GlobalDec_matched | ModelClock_kNN_drift | cum_gap | -15.6978 ± 25.5341 | 10.0000 | 0.1977 | 0.1934 | NA | NA |
| LT_clean | RL_Decay_kNN | LocalClock_kNN_drift | cum_gap | -23.7170 ± 20.5220 | 10.0000 | 0.0281 | 0.0371 | NA | NA |
| LT_clean | RL_Decay_kNN | LocalTrig_HardReset_kNN | cum_gap | 11.0545 ± 11.4801 | 10.0000 | 0.0573 | 0.1055 | NA | NA |
| LT_clean | LocalClock_kNN_drift | ModelClock_kNN_drift | cum_gap | 2.5879 ± 22.2993 | 10.0000 | 0.7988 | 0.5566 | NA | NA |
| LT_clean | RL_Decay_kNN | GlobalTrig_GlobalDec_matched | cum_gap | -5.4312 ± 13.8553 | 10.0000 | 0.3983 | 0.3750 | NA | NA |
| LT_clean | RL_Decay - LocalClock_drift | GlobalTrig_matched - ModelClock_drift | 2x2_trigger_by_support_interaction | -8.0191 ± 25.5701 | 10.0000 | 0.4960 | 0.5566 | NA | NA |

### 1_Kish_vs_abs

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | ModelClock_drift_abs_neff | ModelClock_kNN_drift | cum_gap | -4.6682 ± 8.6570 | 10.0000 | 0.2535 | 0.3750 | NA | NA |
| S1_sev | ModelClock_drift_abs_neff | ModelClock_kNN_drift | cum_gap | -9.9432 ± 14.0763 | 10.0000 | 0.1445 | 0.1602 | NA | NA |
| S3_global | ModelClock_drift_abs_neff | ModelClock_kNN_drift | cum_gap | -6.3580 ± 17.5697 | 10.0000 | 0.4341 | 0.4316 | NA | NA |
| LT_S0 | ModelClock_drift_abs_neff | ModelClock_kNN_drift | cum_gap | -1.9529 ± 9.7209 | 10.0000 | 0.6603 | 0.3750 | NA | NA |
| LT_clean | ModelClock_drift_abs_neff | ModelClock_kNN_drift | cum_gap | -1.1410 ± 13.6133 | 10.0000 | 0.8538 | 0.5566 | NA | NA |
| S0 | RL_Decay_abs_neff | RL_Decay_kNN | cum_gap | -5.0119 ± 3.4635 | 10.0000 | 0.0096 | 0.0098 | NA | NA |
| S1_sev | RL_Decay_abs_neff | RL_Decay_kNN | cum_gap | -3.3668 ± 6.4467 | 10.0000 | 0.2677 | 0.3223 | NA | NA |
| S3_global | RL_Decay_abs_neff | RL_Decay_kNN | cum_gap | 6.7973 ± 6.2920 | 10.0000 | 0.0371 | 0.0488 | NA | NA |
| LT_S0 | RL_Decay_abs_neff | RL_Decay_kNN | cum_gap | -5.8482 ± 9.6568 | 10.0000 | 0.2039 | 0.2754 | NA | NA |
| LT_clean | RL_Decay_abs_neff | RL_Decay_kNN | cum_gap | -8.8069 ± 12.2251 | 10.0000 | 0.1376 | 0.1602 | NA | NA |

### 2_logW_vs_cutoff

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | ModelClock_drift_cutoff005 | ModelClock_kNN_drift | cum_gap | -1.5802 ± 3.0975 | 10.0000 | 0.2782 | 0.4258 | NA | NA |
| S1_sev | ModelClock_drift_cutoff005 | ModelClock_kNN_drift | cum_gap | -1.3720 ± 1.3727 | 10.0000 | 0.0501 | 0.0625 | NA | NA |
| S3_global | ModelClock_drift_cutoff005 | ModelClock_kNN_drift | cum_gap | 0.1660 ± 0.7158 | 10.0000 | 0.6127 | 0.8125 | NA | NA |
| LT_S0 | ModelClock_drift_cutoff005 | ModelClock_kNN_drift | cum_gap | 1.0664 ± 10.9638 | 10.0000 | 0.8308 | 0.7695 | NA | NA |
| LT_clean | ModelClock_drift_cutoff005 | ModelClock_kNN_drift | cum_gap | 4.1025 ± 12.7989 | 10.0000 | 0.4868 | 0.3750 | NA | NA |
| S0 | ModelClock_drift_abs_and_cutoff005 | ModelClock_kNN_drift | cum_gap | -3.0447 ± 12.1332 | 10.0000 | 0.5841 | 0.5566 | NA | NA |
| S1_sev | ModelClock_drift_abs_and_cutoff005 | ModelClock_kNN_drift | cum_gap | -9.8574 ± 13.3118 | 10.0000 | 0.1282 | 0.1309 | NA | NA |
| S3_global | ModelClock_drift_abs_and_cutoff005 | ModelClock_kNN_drift | cum_gap | -6.7470 ± 17.8824 | 10.0000 | 0.4155 | 0.4922 | NA | NA |
| LT_S0 | ModelClock_drift_abs_and_cutoff005 | ModelClock_kNN_drift | cum_gap | -5.3211 ± 17.3596 | 10.0000 | 0.5056 | 0.4316 | NA | NA |
| LT_clean | ModelClock_drift_abs_and_cutoff005 | ModelClock_kNN_drift | cum_gap | -6.9754 ± 15.7502 | 10.0000 | 0.3426 | 0.3223 | NA | NA |
| S0 | RL_Decay_cutoff005 | RL_Decay_kNN | cum_gap | -0.1599 ± 0.4193 | 10.0000 | 0.4106 | 1.0000 | NA | NA |
| S1_sev | RL_Decay_cutoff005 | RL_Decay_kNN | cum_gap | -0.7669 ± 1.2388 | 10.0000 | 0.1949 | 0.1562 | NA | NA |
| S3_global | RL_Decay_cutoff005 | RL_Decay_kNN | cum_gap | -0.1216 ± 1.5395 | 10.0000 | 0.8621 | 1.0000 | NA | NA |
| LT_S0 | RL_Decay_cutoff005 | RL_Decay_kNN | cum_gap | -0.3594 ± 0.8655 | 10.0000 | 0.3721 | 0.4375 | NA | NA |
| LT_clean | RL_Decay_cutoff005 | RL_Decay_kNN | cum_gap | -0.4476 ± 2.0719 | 10.0000 | 0.6367 | 0.5781 | NA | NA |

### 3_clock_choice

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | GlobalClock_kNN | ModelClock_kNN_drift | cum_gap | -4.0464 ± 8.0458 | 10.0000 | 0.2846 | 0.4922 | NA | NA |
| S1_sev | GlobalClock_kNN | ModelClock_kNN_drift | cum_gap | 5.2670 ± 8.0262 | 10.0000 | 0.1718 | 0.1934 | NA | NA |
| S3_global | GlobalClock_kNN | ModelClock_kNN_drift | cum_gap | 25.0229 ± 13.1076 | 10.0000 | 0.0019 | 0.0039 | NA | NA |
| LT_S0 | GlobalClock_kNN | ModelClock_kNN_drift | cum_gap | -19.0437 ± 13.1747 | 10.0000 | 0.0097 | 0.0137 | NA | NA |
| LT_clean | GlobalClock_kNN | ModelClock_kNN_drift | cum_gap | 18.9764 ± 18.5693 | 10.0000 | 0.0461 | 0.1309 | NA | NA |
| S0 | GlobalClock_kNN | LocalClock_kNN_drift | cum_gap | -14.7051 ± 8.4861 | 10.0000 | 0.0035 | 0.0059 | NA | NA |
| S1_sev | GlobalClock_kNN | LocalClock_kNN_drift | cum_gap | 1.9349 ± 8.7336 | 10.0000 | 0.6283 | 1.0000 | NA | NA |
| S3_global | GlobalClock_kNN | LocalClock_kNN_drift | cum_gap | 5.4053 ± 11.8184 | 10.0000 | 0.3278 | 0.2324 | NA | NA |
| LT_S0 | GlobalClock_kNN | LocalClock_kNN_drift | cum_gap | -20.5343 ± 15.6282 | 10.0000 | 0.0156 | 0.0371 | NA | NA |
| LT_clean | GlobalClock_kNN | LocalClock_kNN_drift | cum_gap | 16.3885 ± 15.7411 | 10.0000 | 0.0429 | 0.0488 | NA | NA |
| S0 | ModelClock_kNN_drift | LocalClock_kNN_drift | cum_gap | -10.6587 ± 8.4806 | 10.0000 | 0.0193 | 0.0273 | NA | NA |
| S1_sev | ModelClock_kNN_drift | LocalClock_kNN_drift | cum_gap | -3.3321 ± 11.0321 | 10.0000 | 0.5116 | 0.5566 | NA | NA |
| S3_global | ModelClock_kNN_drift | LocalClock_kNN_drift | cum_gap | -19.6176 ± 13.2492 | 10.0000 | 0.0085 | 0.0137 | NA | NA |
| LT_S0 | ModelClock_kNN_drift | LocalClock_kNN_drift | cum_gap | -1.4906 ± 17.3980 | 10.0000 | 0.8506 | 0.3223 | NA | NA |
| LT_clean | ModelClock_kNN_drift | LocalClock_kNN_drift | cum_gap | -2.5879 ± 22.2993 | 10.0000 | 0.7988 | 0.5566 | NA | NA |

### 4_soft_strength_vs_hard

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | RL_Decay_eta2.5 | RL_Decay_kNN | cum_gap | -0.4786 ± 1.1618 | 10.0000 | 0.3757 | 0.5625 | NA | NA |
| S1_sev | RL_Decay_eta2.5 | RL_Decay_kNN | cum_gap | 3.9466 ± 4.6694 | 10.0000 | 0.0882 | 0.0645 | NA | NA |
| S3_global | RL_Decay_eta2.5 | RL_Decay_kNN | cum_gap | 7.9823 ± 5.9422 | 10.0000 | 0.0140 | 0.0195 | NA | NA |
| LT_S0 | RL_Decay_eta2.5 | RL_Decay_kNN | cum_gap | 1.0211 ± 5.2104 | 10.0000 | 0.6680 | 0.5566 | NA | NA |
| LT_clean | RL_Decay_eta2.5 | RL_Decay_kNN | cum_gap | 12.8414 ± 11.6189 | 10.0000 | 0.0339 | 0.0273 | NA | NA |
| S0 | RL_Decay_eta8.0 | RL_Decay_kNN | cum_gap | -0.4673 ± 1.2695 | 10.0000 | 0.4265 | 0.4375 | NA | NA |
| S1_sev | RL_Decay_eta8.0 | RL_Decay_kNN | cum_gap | -3.5692 ± 4.8085 | 10.0000 | 0.1274 | 0.0273 | NA | NA |
| S3_global | RL_Decay_eta8.0 | RL_Decay_kNN | cum_gap | -5.3610 ± 5.3447 | 10.0000 | 0.0494 | 0.0371 | NA | NA |
| LT_S0 | RL_Decay_eta8.0 | RL_Decay_kNN | cum_gap | 2.3964 ± 2.5140 | 10.0000 | 0.0594 | 0.0840 | NA | NA |
| LT_clean | RL_Decay_eta8.0 | RL_Decay_kNN | cum_gap | -6.5429 ± 7.0886 | 10.0000 | 0.0664 | 0.0488 | NA | NA |
| S0 | LocalTrig_HardReset_kNN | RL_Decay_kNN | cum_gap | -0.9897 ± 2.9062 | 10.0000 | 0.4608 | 1.0000 | NA | NA |
| S1_sev | LocalTrig_HardReset_kNN | RL_Decay_kNN | cum_gap | -5.9825 ± 6.8116 | 10.0000 | 0.0782 | 0.0645 | NA | NA |
| S3_global | LocalTrig_HardReset_kNN | RL_Decay_kNN | cum_gap | -11.4303 ± 6.5731 | 10.0000 | 0.0034 | 0.0039 | NA | NA |
| LT_S0 | LocalTrig_HardReset_kNN | RL_Decay_kNN | cum_gap | 9.8937 ± 7.1267 | 10.0000 | 0.0119 | 0.0059 | NA | NA |
| LT_clean | LocalTrig_HardReset_kNN | RL_Decay_kNN | cum_gap | -11.0545 ± 11.4801 | 10.0000 | 0.0573 | 0.1055 | NA | NA |
| S0 | RL_Decay_eta2.5 | LocalTrig_HardReset_kNN | cum_gap | 0.5111 ± 2.0011 | 10.0000 | 0.5776 | 0.8125 | NA | NA |
| S1_sev | RL_Decay_eta2.5 | LocalTrig_HardReset_kNN | cum_gap | 9.9291 ± 7.5366 | 10.0000 | 0.0154 | 0.0195 | NA | NA |
| S3_global | RL_Decay_eta2.5 | LocalTrig_HardReset_kNN | cum_gap | 19.4127 ± 9.6298 | 10.0000 | 0.0014 | 0.0039 | NA | NA |
| LT_S0 | RL_Decay_eta2.5 | LocalTrig_HardReset_kNN | cum_gap | -8.8725 ± 7.6108 | 10.0000 | 0.0270 | 0.0273 | NA | NA |
| LT_clean | RL_Decay_eta2.5 | LocalTrig_HardReset_kNN | cum_gap | 23.8960 ± 12.1451 | 10.0000 | 0.0016 | 0.0059 | NA | NA |
| S0 | RL_Decay_eta8.0 | LocalTrig_HardReset_kNN | cum_gap | 0.5224 ± 2.6908 | 10.0000 | 0.6709 | 0.6875 | NA | NA |
| S1_sev | RL_Decay_eta8.0 | LocalTrig_HardReset_kNN | cum_gap | 2.4133 ± 5.6059 | 10.0000 | 0.3556 | 0.2324 | NA | NA |
| S3_global | RL_Decay_eta8.0 | LocalTrig_HardReset_kNN | cum_gap | 6.0693 ± 5.0949 | 10.0000 | 0.0246 | 0.0137 | NA | NA |
| LT_S0 | RL_Decay_eta8.0 | LocalTrig_HardReset_kNN | cum_gap | -7.4973 ± 8.0390 | 10.0000 | 0.0641 | 0.0273 | NA | NA |
| LT_clean | RL_Decay_eta8.0 | LocalTrig_HardReset_kNN | cum_gap | 4.5116 ± 7.5577 | 10.0000 | 0.2099 | 0.2324 | NA | NA |

### 5_detector_calibration

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | RL_Decay_naive_z | RL_Decay_kNN | cum_gap | 38.9063 ± 14.9217 | 10.0000 | 0.0002296 | 0.0020 | NA | NA |
| S0 | RL_Decay_naive_z | RL_Decay_kNN | n_triggers | 138.8000 ± 14.7871 | 10.0000 | 5.352e-09 | 0.0020 | NA | NA |
| S0 | RL_Decay_naive_z | RL_Decay_kNN | triggers_per_1k_checks | 48.1867 ± 4.9757 | 10.0000 | 4.06e-09 | 0.0020 | NA | NA |
| S0 | RL_Decay_naive_z | RL_Decay_kNN | clean_decayed_mass | 4430.6451 ± 210.4691 | 10.0000 | 3.978e-12 | 0.0020 | NA | NA |
| S1_sev | RL_Decay_naive_z | RL_Decay_kNN | cum_gap | 25.7175 ± 15.3085 | 10.0000 | 0.0042 | 0.0020 | NA | NA |
| S1_sev | RL_Decay_naive_z | RL_Decay_kNN | n_triggers | 150.1000 ± 7.6932 | 10.0000 | 7.861e-12 | 0.0020 | NA | NA |
| S1_sev | RL_Decay_naive_z | RL_Decay_kNN | triggers_per_1k_checks | 50.2406 ± 2.7446 | 10.0000 | 1.392e-11 | 0.0020 | NA | NA |
| S1_sev | RL_Decay_naive_z | RL_Decay_kNN | clean_decayed_mass | 2753.0516 ± 236.2003 | 10.0000 | 7.843e-10 | 0.0020 | NA | NA |
| S3_global | RL_Decay_naive_z | RL_Decay_kNN | cum_gap | 6.7133 ± 22.5932 | 10.0000 | 0.5184 | 0.5566 | NA | NA |
| S3_global | RL_Decay_naive_z | RL_Decay_kNN | n_triggers | 160.0000 ± 14.6216 | 10.0000 | 1.374e-09 | 0.0020 | NA | NA |
| S3_global | RL_Decay_naive_z | RL_Decay_kNN | triggers_per_1k_checks | 48.7387 ± 5.0387 | 10.0000 | 4.103e-09 | 0.0020 | NA | NA |
| S3_global | RL_Decay_naive_z | RL_Decay_kNN | clean_decayed_mass | 0.0000 ± 0.0000 | 10.0000 | 1.0000 | 1.0000 | NA | NA |
| LT_S0 | RL_Decay_naive_z | RL_Decay_kNN | cum_gap | 81.3777 ± 37.5895 | 10.0000 | 0.0008507 | 0.0039 | NA | NA |
| LT_S0 | RL_Decay_naive_z | RL_Decay_kNN | n_triggers | 283.9000 ± 20.6408 | 10.0000 | 1.794e-10 | 0.0020 | NA | NA |
| LT_S0 | RL_Decay_naive_z | RL_Decay_kNN | triggers_per_1k_checks | 54.8354 ± 4.0883 | 10.0000 | 2.245e-10 | 0.0020 | NA | NA |
| LT_S0 | RL_Decay_naive_z | RL_Decay_kNN | clean_decayed_mass | 6983.4167 ± 312.1765 | 10.0000 | 2.306e-12 | 0.0020 | NA | NA |
| LT_clean | RL_Decay_naive_z | RL_Decay_kNN | cum_gap | 75.2153 ± 35.7398 | 10.0000 | 0.0010 | 0.0020 | NA | NA |
| LT_clean | RL_Decay_naive_z | RL_Decay_kNN | n_triggers | 307.2000 ± 19.7895 | 10.0000 | 6.087e-11 | 0.0020 | NA | NA |
| LT_clean | RL_Decay_naive_z | RL_Decay_kNN | triggers_per_1k_checks | 57.4575 ± 4.7660 | 10.0000 | 5.808e-10 | 0.0020 | NA | NA |
| LT_clean | RL_Decay_naive_z | RL_Decay_kNN | clean_decayed_mass | 3577.9379 ± 282.9193 | 10.0000 | 3.793e-10 | 0.0020 | NA | NA |

### 6_warm_centering

| 场景/宏 | M1 | M2 | 指标 | 配对均差 ± CI95 | n | paired-t p | Wilcoxon p（敏感性） | Holm p | Holm拒绝 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | RL_Decay_uncentered | RL_Decay_kNN | cum_gap | -31.1276 ± 15.4695 | 10.0000 | 0.0014 | 0.0039 | NA | NA |
| S1_sev | RL_Decay_uncentered | RL_Decay_kNN | cum_gap | -28.5526 ± 13.1373 | 10.0000 | 0.0008285 | 0.0039 | NA | NA |
| S3_global | RL_Decay_uncentered | RL_Decay_kNN | cum_gap | -47.1659 ± 19.0487 | 10.0000 | 0.0003337 | 0.0039 | NA | NA |
| LT_S0 | RL_Decay_uncentered | RL_Decay_kNN | cum_gap | -36.8737 ± 22.6637 | 10.0000 | 0.0051 | 0.0195 | NA | NA |
| LT_clean | RL_Decay_uncentered | RL_Decay_kNN | cum_gap | -36.2590 ± 22.1662 | 10.0000 | 0.0049 | 0.0137 | NA | NA |
| S0 | Stationary_kNN_uncentered | Stationary_kNN | cum_gap | -29.5600 ± 14.9634 | 10.0000 | 0.0016 | 0.0039 | NA | NA |
| S1_sev | Stationary_kNN_uncentered | Stationary_kNN | cum_gap | -24.2624 ± 16.6006 | 10.0000 | 0.0091 | 0.0273 | NA | NA |
| S3_global | Stationary_kNN_uncentered | Stationary_kNN | cum_gap | -34.1105 ± 20.9618 | 10.0000 | 0.0051 | 0.0098 | NA | NA |
| LT_S0 | Stationary_kNN_uncentered | Stationary_kNN | cum_gap | -39.5414 ± 19.9399 | 10.0000 | 0.0015 | 0.0059 | NA | NA |
| LT_clean | Stationary_kNN_uncentered | Stationary_kNN | cum_gap | -16.1155 ± 24.4908 | 10.0000 | 0.1708 | 0.1934 | NA | NA |
| S0 | ModelClock_drift_uncentered | ModelClock_kNN_drift | cum_gap | -14.5499 ± 14.7319 | 10.0000 | 0.0523 | 0.0840 | NA | NA |
| S1_sev | ModelClock_drift_uncentered | ModelClock_kNN_drift | cum_gap | -17.3090 ± 12.2110 | 10.0000 | 0.0107 | 0.0195 | NA | NA |
| S3_global | ModelClock_drift_uncentered | ModelClock_kNN_drift | cum_gap | -44.9091 ± 15.2064 | 10.0000 | 9.049e-05 | 0.0020 | NA | NA |
| LT_S0 | ModelClock_drift_uncentered | ModelClock_kNN_drift | cum_gap | -30.4328 ± 22.4639 | 10.0000 | 0.0135 | 0.0195 | NA | NA |
| LT_clean | ModelClock_drift_uncentered | ModelClock_kNN_drift | cum_gap | -4.9133 ± 20.9824 | 10.0000 | 0.6091 | 0.6250 | NA | NA |

### 绝对 cum_gap 端点（eta5 仅为复现）

| 方法 | 场景 | mean ± CI95 |
| --- | --- | --- |
| BestFixed | S0 | 715.3505 ± 35.9083 (n=10) |
| BestFixed | S1_sev | 929.1870 ± 25.6555 (n=10) |
| BestFixed | S3_global | 1725.4705 ± 224.6761 (n=10) |
| BestFixed | LT_S0 | 1382.5619 ± 87.9842 (n=10) |
| BestFixed | LT_clean | 1805.0096 ± 139.4997 (n=10) |
| Cheapest | S0 | 1536.8369 ± 9.9218 (n=10) |
| Cheapest | S1_sev | 1528.3734 ± 9.4085 (n=10) |
| Cheapest | S3_global | 1522.1568 ± 9.3955 (n=10) |
| Cheapest | LT_S0 | 2892.6519 ± 21.8754 (n=10) |
| Cheapest | LT_clean | 2872.2996 ± 22.8260 (n=10) |
| Stationary_kNN | S0 | 701.7312 ± 11.8790 (n=10) |
| Stationary_kNN | S1_sev | 816.7019 ± 14.9379 (n=10) |
| Stationary_kNN | S3_global | 880.5794 ± 21.2081 (n=10) |
| Stationary_kNN | LT_S0 | 1280.9592 ± 30.7165 (n=10) |
| Stationary_kNN | LT_clean | 1533.9772 ± 32.4363 (n=10) |
| GlobalClock_kNN | S0 | 708.9190 ± 13.3596 (n=10) |
| GlobalClock_kNN | S1_sev | 810.5407 ± 12.9747 (n=10) |
| GlobalClock_kNN | S3_global | 856.2752 ± 12.4229 (n=10) |
| GlobalClock_kNN | LT_S0 | 1292.2183 ± 26.8258 (n=10) |
| GlobalClock_kNN | LT_clean | 1506.0619 ± 23.6960 (n=10) |
| ModelClock_kNN_dev | S0 | 701.2692 ± 13.6110 (n=10) |
| ModelClock_kNN_dev | S1_sev | 812.6337 ± 11.3733 (n=10) |
| ModelClock_kNN_dev | S3_global | 862.1373 ± 16.6287 (n=10) |
| ModelClock_kNN_dev | LT_S0 | 1285.1196 ± 26.3247 (n=10) |
| ModelClock_kNN_dev | LT_clean | 1507.0959 ± 25.3382 (n=10) |
| ModelClock_kNN_drift | S0 | 712.9654 ± 9.3019 (n=10) |
| ModelClock_kNN_drift | S1_sev | 805.2736 ± 16.6813 (n=10) |
| ModelClock_kNN_drift | S3_global | 831.2522 ± 12.1770 (n=10) |
| ModelClock_kNN_drift | LT_S0 | 1311.2620 ± 30.3092 (n=10) |
| ModelClock_kNN_drift | LT_clean | 1487.0855 ± 23.2572 (n=10) |
| SlidingWindow_kNN | S0 | 713.3710 ± 11.8624 (n=10) |
| SlidingWindow_kNN | S1_sev | 815.1865 ± 14.5663 (n=10) |
| SlidingWindow_kNN | S3_global | 870.5947 ± 12.3534 (n=10) |
| SlidingWindow_kNN | LT_S0 | 1352.7622 ± 25.3224 (n=10) |
| SlidingWindow_kNN | LT_clean | 1554.4707 ± 26.1692 (n=10) |
| LocalClock_kNN_dev | S0 | 710.4293 ± 14.0137 (n=10) |
| LocalClock_kNN_dev | S1_sev | 821.8896 ± 15.8781 (n=10) |
| LocalClock_kNN_dev | S3_global | 880.2149 ± 15.7999 (n=10) |
| LocalClock_kNN_dev | LT_S0 | 1296.3868 ± 24.3744 (n=10) |
| LocalClock_kNN_dev | LT_clean | 1521.2235 ± 27.0100 (n=10) |
| LocalClock_kNN_drift | S0 | 723.6241 ± 11.9175 (n=10) |
| LocalClock_kNN_drift | S1_sev | 808.6058 ± 9.6418 (n=10) |
| LocalClock_kNN_drift | S3_global | 850.8698 ± 14.2231 (n=10) |
| LocalClock_kNN_drift | LT_S0 | 1312.7526 ± 22.0672 (n=10) |
| LocalClock_kNN_drift | LT_clean | 1489.6734 ± 21.8180 (n=10) |
| GlobalTrig_GlobalDec_matched | S0 | 700.1234 ± 11.7545 (n=10) |
| GlobalTrig_GlobalDec_matched | S1_sev | 785.0030 ± 14.1399 (n=10) |
| GlobalTrig_GlobalDec_matched | S3_global | 808.4377 ± 13.6461 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_S0 | 1279.7779 ± 29.4798 (n=10) |
| GlobalTrig_GlobalDec_matched | LT_clean | 1471.3876 ± 26.4420 (n=10) |
| GlobalTrig_GlobalDec_dev | S0 | 700.6274 ± 11.9286 (n=10) |
| GlobalTrig_GlobalDec_dev | S1_sev | 784.4118 ± 11.9535 (n=10) |
| GlobalTrig_GlobalDec_dev | S3_global | 798.6000 ± 8.2619 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_S0 | 1289.4464 ± 32.9960 (n=10) |
| GlobalTrig_GlobalDec_dev | LT_clean | 1465.1581 ± 29.4874 (n=10) |
| LocalTrig_HardReset_kNN | S0 | 700.8973 ± 10.8722 (n=10) |
| LocalTrig_HardReset_kNN | S1_sev | 782.6327 ± 17.0324 (n=10) |
| LocalTrig_HardReset_kNN | S3_global | 812.1180 ± 13.8235 (n=10) |
| LocalTrig_HardReset_kNN | LT_S0 | 1289.2246 ± 29.4501 (n=10) |
| LocalTrig_HardReset_kNN | LT_clean | 1454.9019 ± 29.4958 (n=10) |
| RL_Decay_kNN | S0 | 701.8870 ± 11.5819 (n=10) |
| RL_Decay_kNN | S1_sev | 788.6152 ± 15.3723 (n=10) |
| RL_Decay_kNN | S3_global | 823.5483 ± 14.1224 (n=10) |
| RL_Decay_kNN | LT_S0 | 1279.3309 ± 28.2069 (n=10) |
| RL_Decay_kNN | LT_clean | 1465.9564 ± 34.9712 (n=10) |
| DiscountedLinUCB_Fixed | S0 | 716.0944 ± 13.3198 (n=10) |
| DiscountedLinUCB_Fixed | S1_sev | 805.0188 ± 15.4898 (n=10) |
| DiscountedLinUCB_Fixed | S3_global | 811.6578 ± 19.3167 (n=10) |
| DiscountedLinUCB_Fixed | LT_S0 | 1328.6114 ± 23.9521 (n=10) |
| DiscountedLinUCB_Fixed | LT_clean | 1521.6450 ± 28.5649 (n=10) |
| ParetoBanditStyle | S0 | 732.2961 ± 17.3900 (n=10) |
| ParetoBanditStyle | S1_sev | 833.3443 ± 12.1100 (n=10) |
| ParetoBanditStyle | S3_global | 886.4912 ± 14.9388 (n=10) |
| ParetoBanditStyle | LT_S0 | 1345.4657 ± 25.1025 (n=10) |
| ParetoBanditStyle | LT_clean | 1550.0337 ± 23.8534 (n=10) |
| dLinUCB_MultiSlave | S0 | 738.5320 ± 28.6696 (n=10) |
| dLinUCB_MultiSlave | S1_sev | 821.7142 ± 16.9637 (n=10) |
| dLinUCB_MultiSlave | S3_global | 823.9281 ± 25.0529 (n=10) |
| dLinUCB_MultiSlave | LT_S0 | 1556.6047 ± 107.8025 (n=10) |
| dLinUCB_MultiSlave | LT_clean | 1633.7170 ± 47.5397 (n=10) |
| ModelClock_drift_abs_neff | S0 | 708.2972 ± 13.5543 (n=10) |
| ModelClock_drift_abs_neff | S1_sev | 795.3304 ± 16.2663 (n=10) |
| ModelClock_drift_abs_neff | S3_global | 824.8942 ± 16.5247 (n=10) |
| ModelClock_drift_abs_neff | LT_S0 | 1309.3091 ± 28.2838 (n=10) |
| ModelClock_drift_abs_neff | LT_clean | 1485.9444 ± 24.1101 (n=10) |
| ModelClock_drift_cutoff005 | S0 | 711.3852 ± 8.7615 (n=10) |
| ModelClock_drift_cutoff005 | S1_sev | 803.9016 ± 16.6923 (n=10) |
| ModelClock_drift_cutoff005 | S3_global | 831.4182 ± 11.8925 (n=10) |
| ModelClock_drift_cutoff005 | LT_S0 | 1312.3284 ± 23.2329 (n=10) |
| ModelClock_drift_cutoff005 | LT_clean | 1491.1880 ± 23.8756 (n=10) |
| ModelClock_drift_abs_and_cutoff005 | S0 | 709.9207 ± 15.9476 (n=10) |
| ModelClock_drift_abs_and_cutoff005 | S1_sev | 795.4162 ± 14.7737 (n=10) |
| ModelClock_drift_abs_and_cutoff005 | S3_global | 824.5052 ± 16.8197 (n=10) |
| ModelClock_drift_abs_and_cutoff005 | LT_S0 | 1305.9408 ± 17.4323 (n=10) |
| ModelClock_drift_abs_and_cutoff005 | LT_clean | 1480.1100 ± 26.7712 (n=10) |
| RL_Decay_abs_neff | S0 | 696.8751 ± 12.1883 (n=10) |
| RL_Decay_abs_neff | S1_sev | 785.2484 ± 15.2441 (n=10) |
| RL_Decay_abs_neff | S3_global | 830.3457 ± 14.9623 (n=10) |
| RL_Decay_abs_neff | LT_S0 | 1273.4827 ± 29.2164 (n=10) |
| RL_Decay_abs_neff | LT_clean | 1457.1495 ± 31.5605 (n=10) |
| RL_Decay_cutoff005 | S0 | 701.7271 ± 11.4124 (n=10) |
| RL_Decay_cutoff005 | S1_sev | 787.8484 ± 14.8366 (n=10) |
| RL_Decay_cutoff005 | S3_global | 823.4267 ± 13.5795 (n=10) |
| RL_Decay_cutoff005 | LT_S0 | 1278.9715 ± 28.3868 (n=10) |
| RL_Decay_cutoff005 | LT_clean | 1465.5088 ± 35.8704 (n=10) |
| RL_Decay_eta2.5 | S0 | 701.4084 ± 11.0390 (n=10) |
| RL_Decay_eta2.5 | S1_sev | 792.5619 ± 13.1431 (n=10) |
| RL_Decay_eta2.5 | S3_global | 831.5307 ± 14.1100 (n=10) |
| RL_Decay_eta2.5 | LT_S0 | 1280.3520 ± 28.1186 (n=10) |
| RL_Decay_eta2.5 | LT_clean | 1478.7978 ± 33.7216 (n=10) |
| RL_Decay_eta5.0 | S0 | 701.8870 ± 11.5819 (n=10) |
| RL_Decay_eta5.0 | S1_sev | 788.6152 ± 15.3723 (n=10) |
| RL_Decay_eta5.0 | S3_global | 823.5483 ± 14.1224 (n=10) |
| RL_Decay_eta5.0 | LT_S0 | 1279.3309 ± 28.2069 (n=10) |
| RL_Decay_eta5.0 | LT_clean | 1465.9564 ± 34.9712 (n=10) |
| RL_Decay_eta8.0 | S0 | 701.4197 ± 10.9845 (n=10) |
| RL_Decay_eta8.0 | S1_sev | 785.0460 ± 14.2483 (n=10) |
| RL_Decay_eta8.0 | S3_global | 818.1874 ± 10.6151 (n=10) |
| RL_Decay_eta8.0 | LT_S0 | 1281.7273 ± 29.1237 (n=10) |
| RL_Decay_eta8.0 | LT_clean | 1459.4135 ± 29.3471 (n=10) |
| RL_Decay_naive_z | S0 | 740.7933 ± 16.8684 (n=10) |
| RL_Decay_naive_z | S1_sev | 814.3327 ± 16.7808 (n=10) |
| RL_Decay_naive_z | S3_global | 830.2616 ± 19.7360 (n=10) |
| RL_Decay_naive_z | LT_S0 | 1360.7086 ± 48.2875 (n=10) |
| RL_Decay_naive_z | LT_clean | 1541.1717 ± 26.1164 (n=10) |
| RL_Decay_uncentered | S0 | 670.7594 ± 13.5469 (n=10) |
| RL_Decay_uncentered | S1_sev | 760.0626 ± 14.1130 (n=10) |
| RL_Decay_uncentered | S3_global | 776.3824 ± 18.1561 (n=10) |
| RL_Decay_uncentered | LT_S0 | 1242.4572 ± 38.4720 (n=10) |
| RL_Decay_uncentered | LT_clean | 1429.6974 ± 35.5513 (n=10) |
| Stationary_kNN_uncentered | S0 | 672.1712 ± 13.2697 (n=10) |
| Stationary_kNN_uncentered | S1_sev | 792.4395 ± 8.8727 (n=10) |
| Stationary_kNN_uncentered | S3_global | 846.4689 ± 16.4704 (n=10) |
| Stationary_kNN_uncentered | LT_S0 | 1241.4178 ± 36.5094 (n=10) |
| Stationary_kNN_uncentered | LT_clean | 1517.8617 ± 36.2318 (n=10) |
| ModelClock_drift_uncentered | S0 | 698.4155 ± 16.4817 (n=10) |
| ModelClock_drift_uncentered | S1_sev | 787.9646 ± 14.0892 (n=10) |
| ModelClock_drift_uncentered | S3_global | 786.3431 ± 12.3506 (n=10) |
| ModelClock_drift_uncentered | LT_S0 | 1280.8292 ± 27.5344 (n=10) |
| ModelClock_drift_uncentered | LT_clean | 1482.1722 ± 23.3577 (n=10) |

## 表 5 — 检测器、逐事件归因与延迟

### 平稳流误报

| 方法 | 场景 | n | mean triggers | mean triggers/1k checks | any-trigger count/n | any-trigger rate | mean clean decayed mass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BestFixed | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| BestFixed | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| BestFixed | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| Cheapest | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| Cheapest | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| Cheapest | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| Stationary_kNN | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| Stationary_kNN | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| Stationary_kNN | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| GlobalClock_kNN | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| GlobalClock_kNN | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| GlobalClock_kNN | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| GlobalTrig_GlobalDec_matched | S0 | 10.0000 | 1.0000 | 1.8939 | 6/10 | 0.6000 | 466.7464 |
| GlobalTrig_GlobalDec_matched | S0_mix | 10.0000 | 1.5000 | 2.8488 | 10/10 | 1.0000 | 743.8840 |
| GlobalTrig_GlobalDec_matched | LT_S0 | 10.0000 | 4.1000 | 3.9058 | 10/10 | 1.0000 | 2333.5885 |
| GlobalTrig_GlobalDec_dev | S0 | 10.0000 | 0.8000 | 1.5201 | 6/10 | 0.6000 | 441.8772 |
| GlobalTrig_GlobalDec_dev | S0_mix | 10.0000 | 1.4000 | 2.6613 | 10/10 | 1.0000 | 784.6464 |
| GlobalTrig_GlobalDec_dev | LT_S0 | 10.0000 | 4.1000 | 3.9230 | 10/10 | 1.0000 | 3063.8319 |
| LocalTrig_HardReset_kNN | S0 | 10.0000 | 0.8000 | 1.5135 | 6/10 | 0.6000 | 140.2000 |
| LocalTrig_HardReset_kNN | S0_mix | 10.0000 | 1.3000 | 2.4607 | 10/10 | 1.0000 | 280.2000 |
| LocalTrig_HardReset_kNN | LT_S0 | 10.0000 | 3.4000 | 3.2363 | 10/10 | 1.0000 | 1008.5000 |
| RL_Decay_kNN | S0 | 10.0000 | 0.9000 | 1.7061 | 6/10 | 0.6000 | 74.4992 |
| RL_Decay_kNN | S0_mix | 10.0000 | 1.5000 | 2.8378 | 10/10 | 1.0000 | 200.4613 |
| RL_Decay_kNN | LT_S0 | 10.0000 | 2.6000 | 2.4646 | 10/10 | 1.0000 | 471.9857 |
| DiscountedLinUCB_Fixed | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ParetoBanditStyle | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ParetoBanditStyle | S0_mix | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ParetoBanditStyle | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| dLinUCB_MultiSlave | S0 | 10.0000 | 5.3000 | 1.8763 | 10/10 | 1.0000 | 0.0000 |
| dLinUCB_MultiSlave | S0_mix | 10.0000 | 5.1000 | 1.7876 | 10/10 | 1.0000 | 0.0000 |
| dLinUCB_MultiSlave | LT_S0 | 10.0000 | 11.7000 | 1.6329 | 10/10 | 1.0000 | 0.0000 |
| ModelClock_drift_abs_neff | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_drift_abs_neff | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_drift_cutoff005 | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_drift_cutoff005 | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_drift_abs_and_cutoff005 | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_drift_abs_and_cutoff005 | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| RL_Decay_abs_neff | S0 | 10.0000 | 1.2000 | 2.2845 | 5/10 | 0.5000 | 112.9217 |
| RL_Decay_abs_neff | LT_S0 | 10.0000 | 3.1000 | 2.9432 | 10/10 | 1.0000 | 564.4156 |
| RL_Decay_cutoff005 | S0 | 10.0000 | 0.9000 | 1.7061 | 6/10 | 0.6000 | 74.4992 |
| RL_Decay_cutoff005 | LT_S0 | 10.0000 | 2.7000 | 2.5565 | 10/10 | 1.0000 | 539.4124 |
| RL_Decay_eta2.5 | S0 | 10.0000 | 0.9000 | 1.7073 | 6/10 | 0.6000 | 50.5363 |
| RL_Decay_eta2.5 | LT_S0 | 10.0000 | 3.4000 | 3.2347 | 10/10 | 1.0000 | 398.6533 |
| RL_Decay_eta5.0 | S0 | 10.0000 | 0.9000 | 1.7061 | 6/10 | 0.6000 | 74.4992 |
| RL_Decay_eta5.0 | LT_S0 | 10.0000 | 2.6000 | 2.4646 | 10/10 | 1.0000 | 471.9857 |
| RL_Decay_eta8.0 | S0 | 10.0000 | 0.8000 | 1.5128 | 6/10 | 0.6000 | 107.7859 |
| RL_Decay_eta8.0 | LT_S0 | 10.0000 | 3.1000 | 2.9429 | 10/10 | 1.0000 | 628.7759 |
| RL_Decay_naive_z | S0 | 10.0000 | 139.7000 | 49.8929 | 10/10 | 1.0000 | 4505.1443 |
| RL_Decay_naive_z | LT_S0 | 10.0000 | 286.5000 | 57.3000 | 10/10 | 1.0000 | 7455.4024 |
| RL_Decay_uncentered | S0 | 10.0000 | 0.7000 | 1.2510 | 6/10 | 0.6000 | 248.3153 |
| RL_Decay_uncentered | LT_S0 | 10.0000 | 4.0000 | 3.7052 | 9/10 | 0.9000 | 1834.5958 |
| Stationary_kNN_uncentered | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| Stationary_kNN_uncentered | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_drift_uncentered | S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |
| ModelClock_drift_uncentered | LT_S0 | 10.0000 | 0.0000 | 0.0000 | 0/10 | 0.0000 | 0.0000 |

### 逐事件检测与条件延迟

检测率以实际观察 seed 为分母；完整运行均为 /10。所有延迟仅条件于 detected，完整报告 n_detected。

| 方法 | 场景 | 事件 | detected/n | 检测率 | global mean/median | region mean/median | target mean/median | event out-of-region mean | 整流 clean triggers mean | 整流 clean mass mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BestFixed | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| BestFixed | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| BestFixed | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| BestFixed | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| BestFixed | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| BestFixed | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| BestFixed | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| BestFixed | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| BestFixed | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| BestFixed | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Cheapest | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalClock_kNN | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_dev | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_kNN_drift | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| SlidingWindow_kNN | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_dev | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| LocalClock_kNN_drift | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| GlobalTrig_GlobalDec_matched | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 100.3000/103.5000 | 21.2000/20.0000 | 13.0000/13.5000 | 0.1000 | 0.6000 | 268.9878 |
| GlobalTrig_GlobalDec_matched | S1_mod | yi_hella_mod | 4/10 | 0.4000 | 698.0000/440.0000 | 134.5000/86.0000 | 79.5000/50.0000 | 0.3000 | 0.7000 | 349.5644 |
| GlobalTrig_GlobalDec_matched | S1_unseen | gpt4_wino_sev | 10/10 | 1.0000 | 193.7000/184.0000 | 38.6000/37.5000 | 15.9000/15.5000 | 0.1000 | 0.6000 | 212.3627 |
| GlobalTrig_GlobalDec_matched | S2_seq | yi_hella_seq | 10/10 | 1.0000 | 104.9000/106.5000 | 22.8000/22.0000 | 13.9000/14.0000 | 0.0000 | 0.5000 | 149.6910 |
| GlobalTrig_GlobalDec_matched | S2_seq | gpt35_gsm_seq | 9/10 | 0.9000 | 267.6667/205.0000 | 52.4444/33.0000 | 10.0000/10.0000 | 0.1000 | 0.5000 | 149.6910 |
| GlobalTrig_GlobalDec_matched | S3_global | yi_global_sev | 10/10 | 1.0000 | 110.3000/108.5000 | 111.3000/109.5000 | 29.4000/28.5000 | 0.0000 | 0.0000 | 0.0000 |
| GlobalTrig_GlobalDec_matched | Recovery | yi_hella_rec | 10/10 | 1.0000 | 112.1000/112.5000 | 24.8000/24.5000 | 14.8000/14.0000 | 0.1000 | 0.9000 | 317.4565 |
| GlobalTrig_GlobalDec_matched | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 93.9000/96.5000 | 24.6000/23.0000 | 15.4000/14.5000 | 1.0000 | 2.9000 | 1128.8632 |
| GlobalTrig_GlobalDec_matched | LT_drift | lt_gpt35_mbpp | 1/10 | 0.1000 | 885.0000/885.0000 | 28.0000/28.0000 | 5.0000/5.0000 | 0.6000 | 3.1000 | 1905.4338 |
| GlobalTrig_GlobalDec_matched | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.5000 | 3.1000 | 1905.4338 |
| GlobalTrig_GlobalDec_dev | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 96.8000/103.5000 | 20.5000/17.5000 | 12.6000/13.0000 | 0.2000 | 0.6000 | 185.5415 |
| GlobalTrig_GlobalDec_dev | S1_mod | yi_hella_mod | 4/10 | 0.4000 | 698.0000/440.0000 | 134.5000/86.0000 | 79.5000/50.0000 | 0.4000 | 0.8000 | 437.0212 |
| GlobalTrig_GlobalDec_dev | S1_unseen | gpt4_wino_sev | 10/10 | 1.0000 | 193.7000/184.0000 | 38.6000/37.5000 | 15.9000/15.5000 | 0.1000 | 0.5000 | 212.4291 |
| GlobalTrig_GlobalDec_dev | S2_seq | yi_hella_seq | 10/10 | 1.0000 | 103.8000/106.5000 | 22.7000/21.5000 | 13.9000/14.0000 | 0.3000 | 0.9000 | 311.1877 |
| GlobalTrig_GlobalDec_dev | S2_seq | gpt35_gsm_seq | 9/10 | 0.9000 | 266.3333/205.0000 | 52.0000/33.0000 | 9.3333/10.0000 | 0.0000 | 0.9000 | 311.1877 |
| GlobalTrig_GlobalDec_dev | S3_global | yi_global_sev | 10/10 | 1.0000 | 111.9000/108.5000 | 112.9000/109.5000 | 30.6000/30.5000 | 0.0000 | 0.0000 | 0.0000 |
| GlobalTrig_GlobalDec_dev | Recovery | yi_hella_rec | 10/10 | 1.0000 | 111.1000/107.5000 | 24.5000/24.5000 | 14.8000/14.0000 | 0.1000 | 0.9000 | 348.5917 |
| GlobalTrig_GlobalDec_dev | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 95.1000/94.0000 | 24.4000/22.5000 | 15.4000/14.0000 | 0.4000 | 1.6000 | 654.6338 |
| GlobalTrig_GlobalDec_dev | LT_drift | lt_gpt35_mbpp | 1/10 | 0.1000 | 1647.0000/1647.0000 | 48.0000/48.0000 | 7.0000/7.0000 | 0.9000 | 3.5000 | 2610.7575 |
| GlobalTrig_GlobalDec_dev | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.7000 | 3.5000 | 2610.7575 |
| LocalTrig_HardReset_kNN | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 102.4000/111.0000 | 21.4000/19.0000 | 13.1000/14.5000 | 0.1000 | 0.6000 | 119.0000 |
| LocalTrig_HardReset_kNN | S1_mod | yi_hella_mod | 4/10 | 0.4000 | 697.5000/439.0000 | 134.2500/85.5000 | 79.2500/49.5000 | 0.3000 | 0.8000 | 159.1000 |
| LocalTrig_HardReset_kNN | S1_unseen | gpt4_wino_sev | 10/10 | 1.0000 | 180.7000/177.5000 | 37.0000/36.5000 | 15.6000/15.0000 | 0.1000 | 0.6000 | 106.5000 |
| LocalTrig_HardReset_kNN | S2_seq | yi_hella_seq | 10/10 | 1.0000 | 102.9000/104.5000 | 22.3000/20.5000 | 13.6000/14.0000 | 0.3000 | 0.6000 | 86.8000 |
| LocalTrig_HardReset_kNN | S2_seq | gpt35_gsm_seq | 8/10 | 0.8000 | 410.8750/317.0000 | 80.2500/61.5000 | 11.2500/10.5000 | 0.1000 | 0.6000 | 86.8000 |
| LocalTrig_HardReset_kNN | S3_global | yi_global_sev | 10/10 | 1.0000 | 110.7000/108.5000 | 111.7000/109.5000 | 30.1000/30.0000 | 0.0000 | 0.0000 | 0.0000 |
| LocalTrig_HardReset_kNN | Recovery | yi_hella_rec | 10/10 | 1.0000 | 109.9000/104.5000 | 23.9000/23.0000 | 14.3000/13.5000 | 0.1000 | 0.7000 | 115.5000 |
| LocalTrig_HardReset_kNN | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 95.5000/97.0000 | 25.1000/24.0000 | 15.5000/15.0000 | 1.0000 | 2.2000 | 604.3000 |
| LocalTrig_HardReset_kNN | LT_drift | lt_gpt35_mbpp | 3/10 | 0.3000 | 1146.0000/1117.0000 | 35.3333/35.0000 | 6.6667/6.0000 | 0.5000 | 2.7000 | 942.6000 |
| LocalTrig_HardReset_kNN | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.4000 | 2.7000 | 942.6000 |
| RL_Decay_kNN | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 100.2000/111.0000 | 20.8000/17.5000 | 12.7000/12.5000 | 0.1000 | 0.4000 | 36.1673 |
| RL_Decay_kNN | S1_mod | yi_hella_mod | 4/10 | 0.4000 | 697.5000/439.0000 | 134.2500/85.5000 | 79.2500/49.5000 | 0.3000 | 0.6000 | 53.7271 |
| RL_Decay_kNN | S1_unseen | gpt4_wino_sev | 10/10 | 1.0000 | 180.7000/177.5000 | 37.0000/36.5000 | 15.6000/15.0000 | 0.0000 | 0.7000 | 51.9727 |
| RL_Decay_kNN | S2_seq | yi_hella_seq | 10/10 | 1.0000 | 103.0000/104.5000 | 22.4000/21.0000 | 13.6000/14.0000 | 0.4000 | 0.7000 | 50.2324 |
| RL_Decay_kNN | S2_seq | gpt35_gsm_seq | 8/10 | 0.8000 | 410.8750/317.0000 | 80.2500/61.5000 | 11.2500/10.5000 | 0.1000 | 0.7000 | 50.2324 |
| RL_Decay_kNN | S3_global | yi_global_sev | 10/10 | 1.0000 | 110.8000/108.5000 | 111.8000/109.5000 | 29.8000/29.5000 | 0.0000 | 0.0000 | 0.0000 |
| RL_Decay_kNN | Recovery | yi_hella_rec | 10/10 | 1.0000 | 110.0000/104.5000 | 24.0000/23.5000 | 14.3000/13.5000 | 0.0000 | 0.3000 | 29.9937 |
| RL_Decay_kNN | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 93.5000/94.0000 | 24.4000/23.0000 | 14.9000/14.5000 | 0.6000 | 1.7000 | 314.0863 |
| RL_Decay_kNN | LT_drift | lt_gpt35_mbpp | 1/10 | 0.1000 | 2042.0000/2042.0000 | 62.0000/62.0000 | 9.0000/9.0000 | 0.4000 | 1.8000 | 324.8840 |
| RL_Decay_kNN | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.4000 | 1.8000 | 324.8840 |
| DiscountedLinUCB_Fixed | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| DiscountedLinUCB_Fixed | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | S1_mod | yi_hella_mod | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | S1_unseen | gpt4_wino_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | S2_seq | yi_hella_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | S2_seq | gpt35_gsm_seq | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | Recovery | yi_hella_rec | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ParetoBanditStyle | LT_drift | lt_mixtral_cons | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| dLinUCB_MultiSlave | S1_sev | yi_hella_sev | 5/10 | 0.5000 | 96.8000/81.0000 | 19.8000/17.0000 | 11.0000/11.0000 | 0.4000 | 3.9000 | 0.0000 |
| dLinUCB_MultiSlave | S1_mod | yi_hella_mod | 9/10 | 0.9000 | 533.6667/399.0000 | 103.3333/78.0000 | 59.6667/49.0000 | 0.0000 | 3.3000 | 0.0000 |
| dLinUCB_MultiSlave | S1_unseen | gpt4_wino_sev | 6/10 | 0.6000 | 258.6667/257.0000 | 52.5000/47.5000 | 15.0000/13.0000 | 0.3000 | 4.0000 | 0.0000 |
| dLinUCB_MultiSlave | S2_seq | yi_hella_seq | 6/10 | 0.6000 | 117.0000/119.5000 | 24.3333/26.0000 | 14.0000/14.0000 | 0.3000 | 3.9000 | 0.0000 |
| dLinUCB_MultiSlave | S2_seq | gpt35_gsm_seq | 3/10 | 0.3000 | 54.0000/49.0000 | 10.6667/10.0000 | 8.0000/10.0000 | 0.4000 | 3.9000 | 0.0000 |
| dLinUCB_MultiSlave | S3_global | yi_global_sev | 9/10 | 0.9000 | 46.1111/39.0000 | 47.1111/40.0000 | 12.4444/14.0000 | 0.0000 | 0.0000 | 0.0000 |
| dLinUCB_MultiSlave | Recovery | yi_hella_rec | 4/10 | 0.4000 | 110.7500/110.5000 | 20.7500/21.0000 | 12.7500/14.0000 | 0.5000 | 3.2000 | 0.0000 |
| dLinUCB_MultiSlave | LT_clean | lt_yi_hella | 6/10 | 0.6000 | 99.8333/91.5000 | 24.5000/25.0000 | 13.5000/14.0000 | 0.3000 | 5.7000 | 0.0000 |
| dLinUCB_MultiSlave | LT_drift | lt_gpt35_mbpp | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 1.2000 | 6.6000 | 0.0000 |
| dLinUCB_MultiSlave | LT_drift | lt_mixtral_cons | 1/10 | 0.1000 | 2773.0000/2773.0000 | 59.0000/59.0000 | 5.0000/5.0000 | 0.9000 | 6.6000 | 0.0000 |
| ModelClock_drift_abs_neff | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_abs_neff | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_abs_neff | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_cutoff005 | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_cutoff005 | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_cutoff005 | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_abs_and_cutoff005 | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_abs_and_cutoff005 | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_abs_and_cutoff005 | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| RL_Decay_abs_neff | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 99.2000/103.5000 | 21.1000/20.0000 | 13.1000/13.5000 | 0.0000 | 0.6000 | 76.2688 |
| RL_Decay_abs_neff | S3_global | yi_global_sev | 10/10 | 1.0000 | 110.2000/108.5000 | 111.2000/109.5000 | 29.9000/28.0000 | 0.0000 | 0.0000 | 0.0000 |
| RL_Decay_abs_neff | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 112.8000/99.0000 | 29.0000/24.5000 | 17.1000/16.5000 | 1.0000 | 2.1000 | 318.0408 |
| RL_Decay_cutoff005 | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 100.2000/111.0000 | 20.8000/17.5000 | 12.7000/12.5000 | 0.1000 | 0.5000 | 58.6803 |
| RL_Decay_cutoff005 | S3_global | yi_global_sev | 10/10 | 1.0000 | 110.8000/108.5000 | 111.8000/109.5000 | 29.8000/29.5000 | 0.0000 | 0.0000 | 0.0000 |
| RL_Decay_cutoff005 | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 93.5000/94.0000 | 24.4000/23.0000 | 14.9000/14.5000 | 0.7000 | 1.9000 | 333.9255 |
| RL_Decay_eta2.5 | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 100.5000/111.0000 | 21.0000/17.5000 | 12.8000/13.0000 | 0.2000 | 0.6000 | 45.5773 |
| RL_Decay_eta2.5 | S3_global | yi_global_sev | 10/10 | 1.0000 | 111.5000/108.5000 | 112.5000/109.5000 | 29.8000/30.0000 | 0.0000 | 0.0000 | 0.0000 |
| RL_Decay_eta2.5 | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 93.6000/97.0000 | 24.4000/23.5000 | 14.7000/14.5000 | 0.8000 | 2.2000 | 255.4251 |
| RL_Decay_eta5.0 | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 100.2000/111.0000 | 20.8000/17.5000 | 12.7000/12.5000 | 0.1000 | 0.4000 | 36.1673 |
| RL_Decay_eta5.0 | S3_global | yi_global_sev | 10/10 | 1.0000 | 110.8000/108.5000 | 111.8000/109.5000 | 29.8000/29.5000 | 0.0000 | 0.0000 | 0.0000 |
| RL_Decay_eta5.0 | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 93.5000/94.0000 | 24.4000/23.0000 | 14.9000/14.5000 | 0.6000 | 1.7000 | 314.0863 |
| RL_Decay_eta8.0 | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 102.4000/111.0000 | 21.4000/19.0000 | 13.0000/14.0000 | 0.1000 | 0.5000 | 80.6799 |
| RL_Decay_eta8.0 | S3_global | yi_global_sev | 10/10 | 1.0000 | 110.7000/108.5000 | 111.7000/109.5000 | 29.7000/29.0000 | 0.0000 | 0.0000 | 0.0000 |
| RL_Decay_eta8.0 | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 92.9000/91.0000 | 24.3000/23.0000 | 15.0000/14.5000 | 0.6000 | 2.1000 | 398.7423 |
| RL_Decay_naive_z | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 88.9000/52.0000 | 19.3000/10.0000 | 7.3000/7.5000 | 14.7000 | 81.5000 | 2789.2188 |
| RL_Decay_naive_z | S3_global | yi_global_sev | 10/10 | 1.0000 | 45.4000/46.0000 | 46.4000/47.0000 | 12.8000/11.0000 | 0.2000 | 0.0000 | 0.0000 |
| RL_Decay_naive_z | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 53.6000/41.5000 | 14.2000/12.0000 | 6.5000/6.5000 | 24.5000 | 150.6000 | 3892.0242 |
| RL_Decay_uncentered | S1_sev | yi_hella_sev | 10/10 | 1.0000 | 154.2000/152.0000 | 32.2000/32.5000 | 20.9000/22.0000 | 0.1000 | 0.7000 | 259.3530 |
| RL_Decay_uncentered | S3_global | yi_global_sev | 10/10 | 1.0000 | 146.8000/136.5000 | 147.8000/137.5000 | 38.7000/39.0000 | 0.0000 | 0.0000 | 0.0000 |
| RL_Decay_uncentered | LT_clean | lt_yi_hella | 10/10 | 1.0000 | 121.0000/126.0000 | 31.8000/32.0000 | 20.8000/20.5000 | 0.8000 | 2.8000 | 1193.6898 |
| Stationary_kNN_uncentered | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN_uncentered | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| Stationary_kNN_uncentered | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_uncentered | S1_sev | yi_hella_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_uncentered | S3_global | yi_global_sev | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |
| ModelClock_drift_uncentered | LT_clean | lt_yi_hella | 0/10 | 0.0000 | NA/NA | NA/NA | NA/NA | 0.0000 | 0.0000 | 0.0000 |

clean_post_triggers / clean_decayed_mass 是整流值，在多事件流中重复展示，不可跨事件相加。

Naive-Z 仅在五个 ablation 流上运行；S1_mod/S1_unseen/S2_seq/LT_drift 的 Naive-Z 检测率不可估计。

### 运行时（跨 seed 中位数，毫秒）

| 方法 | 场景 | n | decision p50 | decision p95 | update p50 | max slaves |
| --- | --- | --- | --- | --- | --- | --- |
| BestFixed | S0 | 10.0000 | 0.0004 | 0.0005 | 0.0012 | NA |
| BestFixed | S0_mix | 10.0000 | 0.0004 | 0.0005 | 0.0012 | NA |
| BestFixed | S1_sev | 10.0000 | 0.0004 | 0.0006 | 0.0012 | NA |
| BestFixed | S1_mod | 10.0000 | 0.0004 | 0.0005 | 0.0011 | NA |
| BestFixed | S1_unseen | 10.0000 | 0.0004 | 0.0005 | 0.0012 | NA |
| BestFixed | S2_seq | 10.0000 | 0.0003 | 0.0005 | 0.00085 | NA |
| BestFixed | S3_global | 10.0000 | 0.0004 | 0.0005 | 0.0011 | NA |
| BestFixed | Recovery | 10.0000 | 0.0004 | 0.0005 | 0.0012 | NA |
| BestFixed | LT_S0 | 10.0000 | 0.0004 | 0.0005 | 0.0012 | NA |
| BestFixed | LT_clean | 10.0000 | 0.0004 | 0.00055 | 0.0013 | NA |
| BestFixed | LT_drift | 10.0000 | 0.0004 | 0.00055 | 0.0012 | NA |
| Cheapest | S0 | 10.0000 | 0.0004 | 0.0005 | 0.0011 | NA |
| Cheapest | S0_mix | 10.0000 | 0.0004 | 0.0005 | 0.0012 | NA |
| Cheapest | S1_sev | 10.0000 | 0.0003 | 0.0005 | 0.00095 | NA |
| Cheapest | S1_mod | 10.0000 | 0.0004 | 0.0005 | 0.0012 | NA |
| Cheapest | S1_unseen | 10.0000 | 0.0004 | 0.0005 | 0.0011 | NA |
| Cheapest | S2_seq | 10.0000 | 0.0003 | 0.0005 | 0.0007 | NA |
| Cheapest | S3_global | 10.0000 | 0.0004 | 0.0005 | 0.0012 | NA |
| Cheapest | Recovery | 10.0000 | 0.00035 | 0.00045 | 0.0009 | NA |
| Cheapest | LT_S0 | 10.0000 | 0.0004 | 0.0005 | 0.0011 | NA |
| Cheapest | LT_clean | 10.0000 | 0.0004 | 0.0005 | 0.0014 | NA |
| Cheapest | LT_drift | 10.0000 | 0.0004 | 0.00055 | 0.0013 | NA |
| Stationary_kNN | S0 | 10.0000 | 3.0031 | 4.0105 | 0.0130 | NA |
| Stationary_kNN | S0_mix | 10.0000 | 2.8456 | 3.7375 | 0.0123 | NA |
| Stationary_kNN | S1_sev | 10.0000 | 3.0123 | 3.8852 | 0.0125 | NA |
| Stationary_kNN | S1_mod | 10.0000 | 2.8153 | 3.9424 | 0.0120 | NA |
| Stationary_kNN | S1_unseen | 10.0000 | 2.8437 | 3.6637 | 0.0121 | NA |
| Stationary_kNN | S2_seq | 10.0000 | 2.8948 | 3.7738 | 0.0122 | NA |
| Stationary_kNN | S3_global | 10.0000 | 2.8449 | 3.5571 | 0.0116 | NA |
| Stationary_kNN | Recovery | 10.0000 | 2.4255 | 3.5051 | 0.0107 | NA |
| Stationary_kNN | LT_S0 | 10.0000 | 3.7728 | 5.1743 | 0.0144 | NA |
| Stationary_kNN | LT_clean | 10.0000 | 3.7117 | 5.1098 | 0.0137 | NA |
| Stationary_kNN | LT_drift | 10.0000 | 3.6113 | 4.8894 | 0.0134 | NA |
| GlobalClock_kNN | S0 | 10.0000 | 2.8033 | 4.0343 | 0.5264 | NA |
| GlobalClock_kNN | S0_mix | 10.0000 | 3.0314 | 3.9726 | 0.6670 | NA |
| GlobalClock_kNN | S1_sev | 10.0000 | 2.9885 | 4.0356 | 0.6632 | NA |
| GlobalClock_kNN | S1_mod | 10.0000 | 3.0514 | 3.9150 | 0.6602 | NA |
| GlobalClock_kNN | S1_unseen | 10.0000 | 2.9800 | 4.1220 | 0.6678 | NA |
| GlobalClock_kNN | S2_seq | 10.0000 | 2.9931 | 3.9230 | 0.6563 | NA |
| GlobalClock_kNN | S3_global | 10.0000 | 3.0901 | 3.9529 | 0.6673 | NA |
| GlobalClock_kNN | Recovery | 10.0000 | 3.2912 | 4.0374 | 0.6770 | NA |
| GlobalClock_kNN | LT_S0 | 10.0000 | 3.5160 | 5.2040 | 0.7258 | NA |
| GlobalClock_kNN | LT_clean | 10.0000 | 3.8622 | 5.1791 | 0.7371 | NA |
| GlobalClock_kNN | LT_drift | 10.0000 | 3.8181 | 5.0983 | 0.7365 | NA |
| ModelClock_kNN_dev | S0 | 10.0000 | 3.0547 | 3.9737 | 0.0892 | NA |
| ModelClock_kNN_dev | S0_mix | 10.0000 | 3.0543 | 3.8817 | 0.0894 | NA |
| ModelClock_kNN_dev | S1_sev | 10.0000 | 2.9991 | 3.9039 | 0.0881 | NA |
| ModelClock_kNN_dev | S1_mod | 10.0000 | 3.0610 | 3.8432 | 0.0887 | NA |
| ModelClock_kNN_dev | S1_unseen | 10.0000 | 3.0651 | 3.9693 | 0.0889 | NA |
| ModelClock_kNN_dev | S2_seq | 10.0000 | 2.9546 | 3.7108 | 0.0871 | NA |
| ModelClock_kNN_dev | S3_global | 10.0000 | 2.8851 | 3.8472 | 0.0848 | NA |
| ModelClock_kNN_dev | Recovery | 10.0000 | 3.1411 | 4.0708 | 0.0905 | NA |
| ModelClock_kNN_dev | LT_S0 | 10.0000 | 3.7873 | 5.5089 | 0.1018 | NA |
| ModelClock_kNN_dev | LT_clean | 10.0000 | 3.8697 | 5.1448 | 0.1021 | NA |
| ModelClock_kNN_dev | LT_drift | 10.0000 | 3.8519 | 5.1913 | 0.1007 | NA |
| ModelClock_kNN_drift | S0 | 10.0000 | 3.1785 | 4.0465 | 0.0914 | NA |
| ModelClock_kNN_drift | S0_mix | 10.0000 | 2.8909 | 3.7748 | 0.0872 | NA |
| ModelClock_kNN_drift | S1_sev | 10.0000 | 2.9217 | 3.8236 | 0.0874 | NA |
| ModelClock_kNN_drift | S1_mod | 10.0000 | 2.8234 | 3.5760 | 0.0865 | NA |
| ModelClock_kNN_drift | S1_unseen | 10.0000 | 2.7213 | 3.5869 | 0.0839 | NA |
| ModelClock_kNN_drift | S2_seq | 10.0000 | 2.7705 | 3.5022 | 0.0827 | NA |
| ModelClock_kNN_drift | S3_global | 10.0000 | 2.8066 | 3.7516 | 0.0862 | NA |
| ModelClock_kNN_drift | Recovery | 10.0000 | 2.8891 | 3.6477 | 0.0859 | NA |
| ModelClock_kNN_drift | LT_S0 | 10.0000 | 3.8543 | 4.9507 | 0.1023 | NA |
| ModelClock_kNN_drift | LT_clean | 10.0000 | 4.0088 | 5.4492 | 0.1028 | NA |
| ModelClock_kNN_drift | LT_drift | 10.0000 | 3.8066 | 5.0054 | 0.1019 | NA |
| SlidingWindow_kNN | S0 | 10.0000 | 2.4025 | 2.8534 | 0.1479 | NA |
| SlidingWindow_kNN | S0_mix | 10.0000 | 2.3952 | 2.8796 | 0.1477 | NA |
| SlidingWindow_kNN | S1_sev | 10.0000 | 2.3907 | 2.8574 | 0.1445 | NA |
| SlidingWindow_kNN | S1_mod | 10.0000 | 2.1845 | 2.8089 | 0.1417 | NA |
| SlidingWindow_kNN | S1_unseen | 10.0000 | 2.3621 | 2.9046 | 0.1436 | NA |
| SlidingWindow_kNN | S2_seq | 10.0000 | 2.4040 | 3.0174 | 0.1562 | NA |
| SlidingWindow_kNN | S3_global | 10.0000 | 2.3663 | 2.9365 | 0.1529 | NA |
| SlidingWindow_kNN | Recovery | 10.0000 | 2.3826 | 2.9668 | 0.1495 | NA |
| SlidingWindow_kNN | LT_S0 | 10.0000 | 2.3605 | 2.9072 | 0.1452 | NA |
| SlidingWindow_kNN | LT_clean | 10.0000 | 2.3881 | 2.8818 | 0.1512 | NA |
| SlidingWindow_kNN | LT_drift | 10.0000 | 2.3844 | 2.9260 | 0.1458 | NA |
| LocalClock_kNN_dev | S0 | 10.0000 | 2.9093 | 3.9034 | 0.2640 | NA |
| LocalClock_kNN_dev | S0_mix | 10.0000 | 2.9468 | 3.6616 | 0.2626 | NA |
| LocalClock_kNN_dev | S1_sev | 10.0000 | 2.8060 | 3.6197 | 0.2464 | NA |
| LocalClock_kNN_dev | S1_mod | 10.0000 | 2.8113 | 3.6666 | 0.2479 | NA |
| LocalClock_kNN_dev | S1_unseen | 10.0000 | 2.8132 | 3.6981 | 0.2460 | NA |
| LocalClock_kNN_dev | S2_seq | 10.0000 | 2.7905 | 3.6007 | 0.2429 | NA |
| LocalClock_kNN_dev | S3_global | 10.0000 | 2.8101 | 3.6316 | 0.2433 | NA |
| LocalClock_kNN_dev | Recovery | 10.0000 | 2.8047 | 3.6827 | 0.2475 | NA |
| LocalClock_kNN_dev | LT_S0 | 10.0000 | 3.6313 | 4.8745 | 0.3396 | NA |
| LocalClock_kNN_dev | LT_clean | 10.0000 | 3.5957 | 4.9318 | 0.3258 | NA |
| LocalClock_kNN_dev | LT_drift | 10.0000 | 3.7643 | 4.9378 | 0.3493 | NA |
| LocalClock_kNN_drift | S0 | 10.0000 | 2.7633 | 3.7100 | 0.2427 | NA |
| LocalClock_kNN_drift | S0_mix | 10.0000 | 2.7759 | 3.5352 | 0.2449 | NA |
| LocalClock_kNN_drift | S1_sev | 10.0000 | 2.7716 | 3.6033 | 0.2423 | NA |
| LocalClock_kNN_drift | S1_mod | 10.0000 | 2.8216 | 3.5971 | 0.2472 | NA |
| LocalClock_kNN_drift | S1_unseen | 10.0000 | 2.7891 | 3.7027 | 0.2430 | NA |
| LocalClock_kNN_drift | S2_seq | 10.0000 | 2.7627 | 3.5943 | 0.2397 | NA |
| LocalClock_kNN_drift | S3_global | 10.0000 | 2.8630 | 3.6241 | 0.2512 | NA |
| LocalClock_kNN_drift | Recovery | 10.0000 | 2.7923 | 3.5846 | 0.2463 | NA |
| LocalClock_kNN_drift | LT_S0 | 10.0000 | 3.6718 | 5.0670 | 0.3395 | NA |
| LocalClock_kNN_drift | LT_clean | 10.0000 | 3.6013 | 4.8589 | 0.3229 | NA |
| LocalClock_kNN_drift | LT_drift | 10.0000 | 3.6048 | 4.9629 | 0.3298 | NA |
| GlobalTrig_GlobalDec_matched | S0 | 10.0000 | 2.8153 | 3.6128 | 0.0318 | NA |
| GlobalTrig_GlobalDec_matched | S0_mix | 10.0000 | 2.7744 | 3.6344 | 0.0320 | NA |
| GlobalTrig_GlobalDec_matched | S1_sev | 10.0000 | 2.8627 | 3.5514 | 0.0312 | NA |
| GlobalTrig_GlobalDec_matched | S1_mod | 10.0000 | 2.8478 | 3.6540 | 0.0322 | NA |
| GlobalTrig_GlobalDec_matched | S1_unseen | 10.0000 | 2.8527 | 4.0153 | 0.0321 | NA |
| GlobalTrig_GlobalDec_matched | S2_seq | 10.0000 | 3.0408 | 3.8670 | 0.0338 | NA |
| GlobalTrig_GlobalDec_matched | S3_global | 10.0000 | 2.8661 | 3.7409 | 0.0326 | NA |
| GlobalTrig_GlobalDec_matched | Recovery | 10.0000 | 2.8654 | 3.7226 | 0.0323 | NA |
| GlobalTrig_GlobalDec_matched | LT_S0 | 10.0000 | 3.6820 | 4.9645 | 0.0361 | NA |
| GlobalTrig_GlobalDec_matched | LT_clean | 10.0000 | 3.8041 | 5.1418 | 0.0372 | NA |
| GlobalTrig_GlobalDec_matched | LT_drift | 10.0000 | 3.7935 | 5.2098 | 0.0373 | NA |
| GlobalTrig_GlobalDec_dev | S0 | 10.0000 | 2.8042 | 3.7219 | 0.0321 | NA |
| GlobalTrig_GlobalDec_dev | S0_mix | 10.0000 | 2.8498 | 3.6789 | 0.0323 | NA |
| GlobalTrig_GlobalDec_dev | S1_sev | 10.0000 | 2.8340 | 3.8886 | 0.0323 | NA |
| GlobalTrig_GlobalDec_dev | S1_mod | 10.0000 | 2.8453 | 3.6439 | 0.0321 | NA |
| GlobalTrig_GlobalDec_dev | S1_unseen | 10.0000 | 2.9111 | 3.6627 | 0.0324 | NA |
| GlobalTrig_GlobalDec_dev | S2_seq | 10.0000 | 2.8960 | 3.7471 | 0.0321 | NA |
| GlobalTrig_GlobalDec_dev | S3_global | 10.0000 | 2.9364 | 3.7484 | 0.0325 | NA |
| GlobalTrig_GlobalDec_dev | Recovery | 10.0000 | 2.8236 | 3.6635 | 0.0318 | NA |
| GlobalTrig_GlobalDec_dev | LT_S0 | 10.0000 | 3.6908 | 4.8897 | 0.0365 | NA |
| GlobalTrig_GlobalDec_dev | LT_clean | 10.0000 | 3.5311 | 4.8636 | 0.0362 | NA |
| GlobalTrig_GlobalDec_dev | LT_drift | 10.0000 | 3.5696 | 4.8682 | 0.0354 | NA |
| LocalTrig_HardReset_kNN | S0 | 10.0000 | 2.8534 | 3.8605 | 0.0330 | NA |
| LocalTrig_HardReset_kNN | S0_mix | 10.0000 | 2.9605 | 3.8375 | 0.0341 | NA |
| LocalTrig_HardReset_kNN | S1_sev | 10.0000 | 2.8953 | 3.8540 | 0.0335 | NA |
| LocalTrig_HardReset_kNN | S1_mod | 10.0000 | 2.9307 | 3.8988 | 0.0344 | NA |
| LocalTrig_HardReset_kNN | S1_unseen | 10.0000 | 2.9495 | 3.7872 | 0.0340 | NA |
| LocalTrig_HardReset_kNN | S2_seq | 10.0000 | 2.8796 | 3.7943 | 0.0334 | NA |
| LocalTrig_HardReset_kNN | S3_global | 10.0000 | 2.8957 | 3.8777 | 0.0336 | NA |
| LocalTrig_HardReset_kNN | Recovery | 10.0000 | 2.9535 | 3.9530 | 0.0342 | NA |
| LocalTrig_HardReset_kNN | LT_S0 | 10.0000 | 3.5834 | 4.8769 | 0.0359 | NA |
| LocalTrig_HardReset_kNN | LT_clean | 10.0000 | 3.5449 | 4.7508 | 0.0358 | NA |
| LocalTrig_HardReset_kNN | LT_drift | 10.0000 | 3.6429 | 4.7776 | 0.0363 | NA |
| RL_Decay_kNN | S0 | 10.0000 | 3.0017 | 3.9234 | 0.0349 | NA |
| RL_Decay_kNN | S0_mix | 10.0000 | 2.9497 | 3.9329 | 0.0344 | NA |
| RL_Decay_kNN | S1_sev | 10.0000 | 2.9505 | 3.9663 | 0.0343 | NA |
| RL_Decay_kNN | S1_mod | 10.0000 | 2.9906 | 4.0227 | 0.0349 | NA |
| RL_Decay_kNN | S1_unseen | 10.0000 | 3.0434 | 3.9444 | 0.0348 | NA |
| RL_Decay_kNN | S2_seq | 10.0000 | 2.9064 | 3.8996 | 0.0339 | NA |
| RL_Decay_kNN | S3_global | 10.0000 | 2.8788 | 3.9024 | 0.0341 | NA |
| RL_Decay_kNN | Recovery | 10.0000 | 2.9752 | 3.9034 | 0.0340 | NA |
| RL_Decay_kNN | LT_S0 | 10.0000 | 3.7210 | 4.9819 | 0.0367 | NA |
| RL_Decay_kNN | LT_clean | 10.0000 | 3.6702 | 5.1931 | 0.0366 | NA |
| RL_Decay_kNN | LT_drift | 10.0000 | 3.6742 | 5.0610 | 0.0365 | NA |
| DiscountedLinUCB_Fixed | S0 | 10.0000 | 1.5755 | 2.1537 | 4.2047 | NA |
| DiscountedLinUCB_Fixed | S0_mix | 10.0000 | 1.5930 | 2.2067 | 4.1443 | NA |
| DiscountedLinUCB_Fixed | S1_sev | 10.0000 | 1.6607 | 2.2140 | 4.1502 | NA |
| DiscountedLinUCB_Fixed | S1_mod | 10.0000 | 1.7801 | 2.4345 | 4.1602 | NA |
| DiscountedLinUCB_Fixed | S1_unseen | 10.0000 | 1.8584 | 2.5234 | 4.2405 | NA |
| DiscountedLinUCB_Fixed | S2_seq | 10.0000 | 1.8270 | 2.4283 | 4.3785 | NA |
| DiscountedLinUCB_Fixed | S3_global | 10.0000 | 1.8087 | 2.4283 | 4.4986 | NA |
| DiscountedLinUCB_Fixed | Recovery | 10.0000 | 1.8543 | 2.4627 | 4.2220 | NA |
| DiscountedLinUCB_Fixed | LT_S0 | 10.0000 | 1.5907 | 2.0750 | 4.2110 | NA |
| DiscountedLinUCB_Fixed | LT_clean | 10.0000 | 1.5776 | 2.0612 | 4.1681 | NA |
| DiscountedLinUCB_Fixed | LT_drift | 10.0000 | 1.6629 | 2.1770 | 4.2193 | NA |
| ParetoBanditStyle | S0 | 10.0000 | 1.8453 | 2.4916 | 4.2507 | NA |
| ParetoBanditStyle | S0_mix | 10.0000 | 1.5910 | 2.0671 | 4.1629 | NA |
| ParetoBanditStyle | S1_sev | 10.0000 | 1.5475 | 2.0222 | 4.0734 | NA |
| ParetoBanditStyle | S1_mod | 10.0000 | 1.5522 | 2.0403 | 4.1218 | NA |
| ParetoBanditStyle | S1_unseen | 10.0000 | 1.4761 | 1.9398 | 4.0854 | NA |
| ParetoBanditStyle | S2_seq | 10.0000 | 1.4941 | 1.9599 | 4.1242 | NA |
| ParetoBanditStyle | S3_global | 10.0000 | 1.5153 | 1.9630 | 4.0840 | NA |
| ParetoBanditStyle | Recovery | 10.0000 | 1.5448 | 2.0549 | 4.1642 | NA |
| ParetoBanditStyle | LT_S0 | 10.0000 | 1.6231 | 2.1746 | 4.2021 | NA |
| ParetoBanditStyle | LT_clean | 10.0000 | 1.5849 | 2.0929 | 4.1598 | NA |
| ParetoBanditStyle | LT_drift | 10.0000 | 1.6752 | 2.2738 | 4.1880 | NA |
| dLinUCB_MultiSlave | S0 | 10.0000 | 1.8066 | 2.4595 | 3.6702 | 2.0000 |
| dLinUCB_MultiSlave | S0_mix | 10.0000 | 1.9612 | 2.5665 | 3.5164 | 3.0000 |
| dLinUCB_MultiSlave | S1_sev | 10.0000 | 1.9850 | 2.6091 | 3.4584 | 3.0000 |
| dLinUCB_MultiSlave | S1_mod | 10.0000 | 1.8930 | 2.5126 | 3.2740 | 3.0000 |
| dLinUCB_MultiSlave | S1_unseen | 10.0000 | 1.9242 | 2.5905 | 3.3163 | 3.0000 |
| dLinUCB_MultiSlave | S2_seq | 10.0000 | 1.7894 | 2.5679 | 3.1936 | 3.0000 |
| dLinUCB_MultiSlave | S3_global | 10.0000 | 1.8739 | 2.5291 | 3.3456 | 3.0000 |
| dLinUCB_MultiSlave | Recovery | 10.0000 | 1.9167 | 2.6435 | 3.3262 | 3.0000 |
| dLinUCB_MultiSlave | LT_S0 | 10.0000 | 2.1338 | 2.8577 | 3.6807 | 3.0000 |
| dLinUCB_MultiSlave | LT_clean | 10.0000 | 2.1972 | 2.9135 | 3.8561 | 3.0000 |
| dLinUCB_MultiSlave | LT_drift | 10.0000 | 2.1066 | 2.8086 | 3.3791 | 3.0000 |
| ModelClock_drift_abs_neff | S0 | 10.0000 | 3.0097 | 4.6035 | 0.0783 | NA |
| ModelClock_drift_abs_neff | S1_sev | 10.0000 | 3.0715 | 3.9944 | 0.0796 | NA |
| ModelClock_drift_abs_neff | S3_global | 10.0000 | 3.1491 | 4.5169 | 0.0814 | NA |
| ModelClock_drift_abs_neff | LT_S0 | 10.0000 | 3.8634 | 5.4540 | 0.0915 | NA |
| ModelClock_drift_abs_neff | LT_clean | 10.0000 | 4.1047 | 5.6353 | 0.0915 | NA |
| ModelClock_drift_cutoff005 | S0 | 10.0000 | 3.2724 | 4.2530 | 0.0925 | NA |
| ModelClock_drift_cutoff005 | S1_sev | 10.0000 | 3.1353 | 4.2489 | 0.0884 | NA |
| ModelClock_drift_cutoff005 | S3_global | 10.0000 | 3.1190 | 3.9658 | 0.0867 | NA |
| ModelClock_drift_cutoff005 | LT_S0 | 10.0000 | 3.6643 | 4.8023 | 0.0987 | NA |
| ModelClock_drift_cutoff005 | LT_clean | 10.0000 | 3.7733 | 5.0428 | 0.0997 | NA |
| ModelClock_drift_abs_and_cutoff005 | S0 | 10.0000 | 3.2138 | 4.1754 | 0.0796 | NA |
| ModelClock_drift_abs_and_cutoff005 | S1_sev | 10.0000 | 3.4077 | 4.5782 | 0.0816 | NA |
| ModelClock_drift_abs_and_cutoff005 | S3_global | 10.0000 | 3.4938 | 4.7454 | 0.0824 | NA |
| ModelClock_drift_abs_and_cutoff005 | LT_S0 | 10.0000 | 4.0444 | 5.0293 | 0.0930 | NA |
| ModelClock_drift_abs_and_cutoff005 | LT_clean | 10.0000 | 3.9867 | 5.0834 | 0.0910 | NA |
| RL_Decay_abs_neff | S0 | 10.0000 | 3.3598 | 4.2737 | 0.0369 | NA |
| RL_Decay_abs_neff | S1_sev | 10.0000 | 3.2821 | 4.2263 | 0.0351 | NA |
| RL_Decay_abs_neff | S3_global | 10.0000 | 3.1777 | 4.3811 | 0.0346 | NA |
| RL_Decay_abs_neff | LT_S0 | 10.0000 | 3.9336 | 5.6468 | 0.0384 | NA |
| RL_Decay_abs_neff | LT_clean | 10.0000 | 4.0594 | 5.6460 | 0.0386 | NA |
| RL_Decay_cutoff005 | S0 | 10.0000 | 3.1603 | 4.1315 | 0.0353 | NA |
| RL_Decay_cutoff005 | S1_sev | 10.0000 | 2.9209 | 4.0354 | 0.0343 | NA |
| RL_Decay_cutoff005 | S3_global | 10.0000 | 3.0255 | 4.1407 | 0.0344 | NA |
| RL_Decay_cutoff005 | LT_S0 | 10.0000 | 3.9204 | 5.4231 | 0.0382 | NA |
| RL_Decay_cutoff005 | LT_clean | 10.0000 | 4.0738 | 5.3840 | 0.0398 | NA |
| RL_Decay_eta2.5 | S0 | 10.0000 | 3.1083 | 4.0587 | 0.0368 | NA |
| RL_Decay_eta2.5 | S1_sev | 10.0000 | 2.8962 | 3.9056 | 0.0338 | NA |
| RL_Decay_eta2.5 | S3_global | 10.0000 | 2.9403 | 4.0359 | 0.0343 | NA |
| RL_Decay_eta2.5 | LT_S0 | 10.0000 | 3.7882 | 5.1113 | 0.0379 | NA |
| RL_Decay_eta2.5 | LT_clean | 10.0000 | 3.7688 | 5.2721 | 0.0381 | NA |
| RL_Decay_eta5.0 | S0 | 10.0000 | 2.9725 | 4.0920 | 0.0353 | NA |
| RL_Decay_eta5.0 | S1_sev | 10.0000 | 2.8404 | 3.9391 | 0.0341 | NA |
| RL_Decay_eta5.0 | S3_global | 10.0000 | 3.0194 | 3.9466 | 0.0352 | NA |
| RL_Decay_eta5.0 | LT_S0 | 10.0000 | 3.7052 | 5.0802 | 0.0385 | NA |
| RL_Decay_eta5.0 | LT_clean | 10.0000 | 3.6692 | 5.0909 | 0.0364 | NA |
| RL_Decay_eta8.0 | S0 | 10.0000 | 3.0648 | 3.9402 | 0.0360 | NA |
| RL_Decay_eta8.0 | S1_sev | 10.0000 | 3.0832 | 3.9649 | 0.0355 | NA |
| RL_Decay_eta8.0 | S3_global | 10.0000 | 2.8547 | 3.8086 | 0.0337 | NA |
| RL_Decay_eta8.0 | LT_S0 | 10.0000 | 3.7152 | 5.0583 | 0.0374 | NA |
| RL_Decay_eta8.0 | LT_clean | 10.0000 | 3.7778 | 5.0961 | 0.0384 | NA |
| RL_Decay_naive_z | S0 | 10.0000 | 2.9963 | 4.0175 | 0.3025 | NA |
| RL_Decay_naive_z | S1_sev | 10.0000 | 3.0413 | 3.8715 | 0.3066 | NA |
| RL_Decay_naive_z | S3_global | 10.0000 | 3.0604 | 4.2256 | 0.3091 | NA |
| RL_Decay_naive_z | LT_S0 | 10.0000 | 3.5834 | 5.2767 | 0.3591 | NA |
| RL_Decay_naive_z | LT_clean | 10.0000 | 3.4737 | 5.0078 | 0.3369 | NA |
| RL_Decay_uncentered | S0 | 10.0000 | 2.9333 | 4.0456 | 0.0350 | NA |
| RL_Decay_uncentered | S1_sev | 10.0000 | 2.8117 | 3.6564 | 0.0335 | NA |
| RL_Decay_uncentered | S3_global | 10.0000 | 2.8779 | 3.9286 | 0.0333 | NA |
| RL_Decay_uncentered | LT_S0 | 10.0000 | 3.5101 | 4.9694 | 0.0368 | NA |
| RL_Decay_uncentered | LT_clean | 10.0000 | 3.5754 | 5.0540 | 0.0366 | NA |
| Stationary_kNN_uncentered | S0 | 10.0000 | 3.0418 | 3.9260 | 0.0130 | NA |
| Stationary_kNN_uncentered | S1_sev | 10.0000 | 2.9825 | 3.9932 | 0.0129 | NA |
| Stationary_kNN_uncentered | S3_global | 10.0000 | 2.7172 | 3.8037 | 0.0123 | NA |
| Stationary_kNN_uncentered | LT_S0 | 10.0000 | 3.7340 | 4.9433 | 0.0138 | NA |
| Stationary_kNN_uncentered | LT_clean | 10.0000 | 3.6708 | 4.9280 | 0.0138 | NA |
| ModelClock_drift_uncentered | S0 | 10.0000 | 2.9115 | 3.9047 | 0.0884 | NA |
| ModelClock_drift_uncentered | S1_sev | 10.0000 | 2.9245 | 3.9796 | 0.0881 | NA |
| ModelClock_drift_uncentered | S3_global | 10.0000 | 3.0375 | 4.0214 | 0.0896 | NA |
| ModelClock_drift_uncentered | LT_S0 | 10.0000 | 3.5851 | 4.9903 | 0.0968 | NA |
| ModelClock_drift_uncentered | LT_clean | 10.0000 | 3.5414 | 4.8076 | 0.0967 | NA |

## failure_and_boundary_diagnostics

以下保留全部未显著优于关键基线的流、观察到的劣势与漏检。“未显著优于”不等于已证明统计等效。性能失败标记使用探索性逐流 Holm；确认性失败另外按其预注册族标记。

| 场景 | 比较器 | 状态 | 配对均差 | CI95 low | CI95 high | 逐流 Holm p |
| --- | --- | --- | --- | --- | --- | --- |
| S0 | Stationary_kNN | observed_loss_not_significant | 0.1558 | -0.5296 | 0.8412 | 1.0000 |
| S0 | GlobalTrig_GlobalDec_matched | observed_loss_not_significant | 1.7636 | -0.8517 | 4.3788 | 0.6460 |
| S0 | GlobalTrig_GlobalDec_dev | observed_loss_not_significant | 1.2596 | -2.0596 | 4.5788 | 1.0000 |
| S0 | LocalTrig_HardReset_kNN | observed_loss_not_significant | 0.9897 | -1.9165 | 3.8959 | 1.0000 |
| S0 | DiscountedLinUCB_Fixed | no_significant_advantage | -14.2074 | -28.5168 | 0.1021 | 0.2567 |
| S0_mix | Stationary_kNN | no_significant_advantage | -1.7676 | -4.4689 | 0.9338 | 0.6918 |
| S0_mix | GlobalTrig_GlobalDec_matched | no_significant_advantage | -2.3393 | -6.3450 | 1.6664 | 0.6918 |
| S0_mix | GlobalTrig_GlobalDec_dev | no_significant_advantage | -2.2437 | -6.4837 | 1.9962 | 0.6918 |
| S0_mix | LocalTrig_HardReset_kNN | no_significant_advantage | -1.6676 | -5.7405 | 2.4053 | 0.6918 |
| S1_sev | ModelClock_kNN_drift | no_significant_advantage | -16.6584 | -30.6916 | -2.6251 | 0.1249 |
| S1_sev | GlobalTrig_GlobalDec_matched | observed_loss_not_significant | 3.6122 | -1.9965 | 9.2209 | 0.3583 |
| S1_sev | GlobalTrig_GlobalDec_dev | observed_loss_not_significant | 4.2035 | -3.9378 | 12.3447 | 0.3583 |
| S1_sev | LocalTrig_HardReset_kNN | observed_loss_not_significant | 5.9825 | -0.8291 | 12.7941 | 0.3128 |
| S1_sev | DiscountedLinUCB_Fixed | no_significant_advantage | -16.4036 | -36.8954 | 4.0881 | 0.3128 |
| S1_mod | Stationary_kNN | significant_loss_within_stream | 2.4841 | 0.9008 | 4.0675 | 0.0373 |
| S1_mod | GlobalTrig_GlobalDec_matched | observed_loss_not_significant | 0.4353 | -5.3711 | 6.2417 | 1.0000 |
| S1_mod | GlobalTrig_GlobalDec_dev | no_significant_advantage | -4.0789 | -11.1370 | 2.9792 | 0.6706 |
| S1_mod | LocalTrig_HardReset_kNN | no_significant_advantage | -0.6009 | -3.0736 | 1.8718 | 1.0000 |
| S1_mod | DiscountedLinUCB_Fixed | no_significant_advantage | -12.9667 | -29.3029 | 3.3695 | 0.4245 |
| S1_unseen | GlobalTrig_GlobalDec_matched | observed_loss_not_significant | 3.3202 | -2.8839 | 9.5244 | 0.3978 |
| S1_unseen | GlobalTrig_GlobalDec_dev | observed_loss_not_significant | 3.2049 | -2.0229 | 8.4326 | 0.3978 |
| S1_unseen | LocalTrig_HardReset_kNN | significant_loss_within_stream | 6.4082 | 2.0616 | 10.7547 | 0.0349 |
| S1_unseen | DiscountedLinUCB_Fixed | no_significant_advantage | -12.7358 | -25.7175 | 0.2460 | 0.1609 |
| S2_seq | ModelClock_kNN_drift | no_significant_advantage | -12.6367 | -25.8297 | 0.5563 | 0.2921 |
| S2_seq | GlobalTrig_GlobalDec_matched | no_significant_advantage | -0.5874 | -12.2905 | 11.1158 | 1.0000 |
| S2_seq | GlobalTrig_GlobalDec_dev | observed_loss_not_significant | 3.7114 | -8.5120 | 15.9349 | 1.0000 |
| S2_seq | LocalTrig_HardReset_kNN | observed_loss_not_significant | 3.3718 | -0.4642 | 7.2078 | 0.3120 |
| S2_seq | DiscountedLinUCB_Fixed | no_significant_advantage | -11.2158 | -27.8112 | 5.3797 | 0.4820 |
| S3_global | ModelClock_kNN_drift | no_significant_advantage | -7.7039 | -23.3594 | 7.9516 | 0.5075 |
| S3_global | GlobalTrig_GlobalDec_matched | significant_loss_within_stream | 15.1107 | 6.9148 | 23.3066 | 0.0096 |
| S3_global | GlobalTrig_GlobalDec_dev | significant_loss_within_stream | 24.9483 | 15.4762 | 34.4204 | 0.0013 |
| S3_global | LocalTrig_HardReset_kNN | significant_loss_within_stream | 11.4303 | 4.8572 | 18.0034 | 0.0103 |
| S3_global | DiscountedLinUCB_Fixed | observed_loss_not_significant | 11.8905 | -10.1701 | 33.9512 | 0.5075 |
| Recovery | Stationary_kNN | no_significant_advantage | -5.3348 | -11.8564 | 1.1868 | 0.4822 |
| Recovery | ModelClock_kNN_drift | no_significant_advantage | -10.9741 | -22.6967 | 0.7486 | 0.3796 |
| Recovery | GlobalTrig_GlobalDec_matched | observed_loss_not_significant | 4.8468 | -1.0611 | 10.7547 | 0.4822 |
| Recovery | GlobalTrig_GlobalDec_dev | observed_loss_not_significant | 4.5665 | -5.1345 | 14.2675 | 0.9440 |
| Recovery | LocalTrig_HardReset_kNN | observed_loss_not_significant | 1.8370 | -4.7690 | 8.4430 | 0.9440 |
| Recovery | DiscountedLinUCB_Fixed | no_significant_advantage | -7.4927 | -27.6664 | 12.6810 | 0.9440 |
| LT_S0 | Stationary_kNN | no_significant_advantage | -1.6283 | -7.1382 | 3.8816 | 1.0000 |
| LT_S0 | GlobalTrig_GlobalDec_matched | no_significant_advantage | -0.4470 | -8.7178 | 7.8239 | 1.0000 |
| LT_S0 | GlobalTrig_GlobalDec_dev | no_significant_advantage | -10.1155 | -24.4523 | 4.2212 | 0.4348 |
| LT_clean | ModelClock_kNN_drift | no_significant_advantage | -21.1291 | -50.7298 | 8.4717 | 0.4225 |
| LT_clean | LocalClock_kNN_drift | no_significant_advantage | -23.7170 | -44.2390 | -3.1950 | 0.1404 |
| LT_clean | GlobalTrig_GlobalDec_matched | no_significant_advantage | -5.4312 | -19.2865 | 8.4241 | 0.7966 |
| LT_clean | GlobalTrig_GlobalDec_dev | observed_loss_not_significant | 0.7983 | -12.9807 | 14.5774 | 0.8986 |
| LT_clean | LocalTrig_HardReset_kNN | observed_loss_not_significant | 11.0545 | -0.4256 | 22.5346 | 0.2293 |
| LT_drift | Stationary_kNN | no_significant_advantage | -1.2901 | -7.9685 | 5.3883 | 1.0000 |
| LT_drift | ModelClock_kNN_drift | no_significant_advantage | -19.6175 | -38.9519 | -0.2831 | 0.2368 |
| LT_drift | GlobalTrig_GlobalDec_matched | no_significant_advantage | -1.7015 | -9.1705 | 5.7675 | 1.0000 |
| LT_drift | GlobalTrig_GlobalDec_dev | no_significant_advantage | -5.4808 | -23.9196 | 12.9579 | 1.0000 |
| LT_drift | LocalTrig_HardReset_kNN | no_significant_advantage | -5.5649 | -11.7992 | 0.6695 | 0.2969 |
| LT_drift | DiscountedLinUCB_Fixed | no_significant_advantage | -40.8203 | -69.1046 | -12.5360 | 0.0586 |

### 未支持的确认性比较

| 族 | 场景/宏 | 比较器 | 配对均差 | paired-t p | Holm p |
| --- | --- | --- | --- | --- | --- |
| H1_localized_drift_macro | S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | GlobalTrig_GlobalDec_matched | 0.2698 | 0.9120 | 1.0000 |
| H1_localized_drift_macro | S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | GlobalTrig_GlobalDec_dev | 1.5678 | 0.5722 | 1.0000 |
| H1_localized_drift_macro | S1_sev,S1_mod,S1_unseen,S2_seq,LT_clean | LocalTrig_HardReset_kNN | 5.2432 | 0.0076 | 0.0227 |
| H2_rare_clean_collateral | LT_clean | ModelClock_kNN_drift | -0.0111 | 0.0306 | 0.0843 |
| H2_rare_clean_collateral | LT_clean | GlobalTrig_GlobalDec_matched | -0.0077 | 0.0628 | 0.0843 |
| H2_rare_clean_collateral | LT_clean | GlobalTrig_GlobalDec_dev | -0.0112 | 0.0217 | 0.0843 |
| H2_rare_clean_collateral | LT_clean | ParetoBanditStyle | -0.0219 | 0.0211 | 0.0843 |
| H3_regime_boundary_locality_vs_global | S1_sev | GlobalTrig_GlobalDec_matched | 3.6122 | 0.1791 | 0.3583 |
| H3_regime_boundary_locality_vs_global | S1_sev | GlobalTrig_GlobalDec_dev | 4.2035 | 0.2728 | 0.3583 |
| H3_regime_boundary_locality_vs_global | S3_global | GlobalTrig_GlobalDec_matched | 15.1107 | 0.0024 | 0.0072 |
| H3_regime_boundary_locality_vs_global | S3_global | GlobalTrig_GlobalDec_dev | 24.9483 | 0.0002132 | 0.0008526 |

### 漏检边界

| 场景 | 事件 | n_detected | n_observed | 预期 n | 检测率 |
| --- | --- | --- | --- | --- | --- |
| S1_mod | yi_hella_mod | 4.0000 | 10.0000 | 10.0000 | 0.4000 |
| S2_seq | gpt35_gsm_seq | 8.0000 | 10.0000 | 10.0000 | 0.8000 |
| LT_drift | lt_gpt35_mbpp | 1.0000 | 10.0000 | 10.0000 | 0.1000 |
| LT_drift | lt_mixtral_cons | 0.0000 | 10.0000 | 10.0000 | 0.0000 |

固定边界审计：S3_global 对两个 global-trigger 控制的比较、所有流的 soft-vs-hard 比较，以及 LT_drift/Recovery 的逐事件检测，均已无条件纳入表 3、表 5 与 JSON mandatory_boundary_audit。稀有域数据不足是机制解释，不从检测率单独推断因果。

## 图件说明与范围

图 1 的符号为机制 JSON 的验证点。重现新样本份额/均值的连续曲线使用等权旧记录的解析公式；其他连线仅连接验证点，不是新实验或平滑结果。JSON 验证点可能已舍入；解析曲线不覆盖这些原始点。以数值 traces 为权威，不使用可能与 traces 不一致的 key_takeaways 文本数字。

图 2 为边际均值及 pointwise t CI，不能据误差棒重叠代替配对检验；不同 marker/数字对应完整图例。图 3 的 global-trigger 控制为 matched，dev 控制完整保留在统计表中。图 4 的 Naive-Z 缺测显示 NA，不补造未运行流的事件检测率；eta5 只显示复现点。

预算配速、第二 encoder 与 five-shot 属于冻结配置中的另行检查，本脚本没有对应日志，不执行、也不宣称完成。

## 输出

- `results\phase2_summary_tables.json`
- `results\phase2_analysis_report.md`
- `paper\figs\fig1_mechanism_proof.pdf`
- `results\fig_previews\fig1_mechanism_proof.png`
- `paper\figs\fig2_tradeoff_active_vs_collateral.pdf`
- `results\fig_previews\fig2_tradeoff_active_vs_collateral.png`
- `paper\figs\fig3_boundary_map.pdf`
- `results\fig_previews\fig3_boundary_map.png`
- `paper\figs\fig4_ablations_and_detector.pdf`
- `results\fig_previews\fig4_ablations_and_detector.png`

## 警告与覆盖限制

- 无。
