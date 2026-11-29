# 双通道 Hybrid CDAC 最终顶层接线

在 `bias_voltage_dac` 新建 `bias2ch_top_n65/schematic`。先检查 Library Manager 中是否有同名 cell，有则打开核对。可选的 `bias2ch_inspect.il` 在 CIW 中用 `load("/你的路径/bias2ch_inspect.il")` 加载，再执行 `bias2chInspect()`。它读取 symbol 引脚和 VCVS 的 CDF 参数，并列出 DAC 或保持单元引脚与接线表的差异。实际 symbol 的大小写与引脚功能以服务器为准。

## 放置实例并命名节点

| 实例 | Master | 引脚与网络 |
|---|---|---|
| XDAC | `bias_voltage_dac/cdac_3b_n65_seg21_mosrst_nov08/symbol` | `Vu→Vu`、`Vl→Vl`、`VDD→VDD`、`VSS→VSS`、`rst→rst`、`Vout→VDAC`。16 个 `en_*` 控制引脚各接顶层同名输入 |
| EBUF | `analogLib/vcvs/symbol` | 控制输入正端接 `VDAC`，负端接 `VSS`，受控电压输出正端接 `VBUS`，负端接 `VSS`。设电压增益为 1 V/V |
| XHA | `bias_voltage_dac/gate_bias_hold_1ch_n65/symbol` | `VIN→VBUS`、`VH→VA`、`sample→sample_A`、`sample_b→sample_A_b`、`VDD→VDD`、`VSS→VSS` |
| XHB | 同 XHA | `VIN→VBUS`、`VH→VB`、`sample→sample_B`、`sample_b→sample_B_b`、`VDD→VDD`、`VSS→VSS` |

顶层建立 27 个标量端口。电源 `VDD`、`VSS` 设 inputOutput。参考电压 `Vu`、`Vl`，控制 `rst`、`sample_A`、`sample_A_b`、`sample_B`、`sample_B_b` 和下列 16 路设 input。两个独立保持输出 `VA`、`VB` 设 output。内部对 `VDAC`、`VBUS` 标网名并保存层级信号，以便对比 DAC 顶板与缓冲后总线。器件的端子角色以 symbol 标示和 Spectre netlist 的 VCVS 连接为准。

```
en_l0    en_l0_b    en_u0    en_u0_b
en_l1    en_l1_b    en_u1    en_u1_b
en_l2    en_l2_b    en_u2    en_u2_b
en_l3    en_l3_b    en_u3    en_u3_b
```

Check and Save 后从此 schematic 生成 symbol。每个 hold 实例已含 1 pF，对外附加的负载只记入外部负载项。EBUF 是本阶段的理想隔离假设。它隔开 DAC 顶板与保持电容的电荷再分配，本模型所得总功耗、噪声、PSRR、失配与建立时间均不包含物理缓冲器的贡献。

## 接入最终 testbench

1. 在一个新 testbench 中放顶层 symbol 和 `bias2ch_seq` 激励 symbol。将 16 个 `en_*`、`rst` 和四个 `sample_*` 逐个同名相连。激励器小写 `vss` 接顶层 `VSS` 和测试台地。激励器有意放在测试台。
2. 以各自独立的理想源驱动 `VDD` 和 `Vu`，标称均为 1 V。标称 `Vl=VSS=0 V`。把扰动加到对应电源或参考即可分别测量。顶层的公共模拟输入来自 EBUF；旧测试台用来模拟 DAC 的脉冲电压源无需接入此节点。
3. 检查生成网表中 `VDAC` 只连 XDAC 输出与缓冲控制输入，`VBUS` 连缓冲输出与两路保持输入，`VA` 和 `VB` 各自接在对应单元的 `VH`。VCVS 应满足 `V(VBUS,VSS) = V(VDAC,VSS)`。ADE 同图保存两输出、两内部节点、复位与采样时钟。在该 testbench 内运行后续所有整机测量。

