# MS-ST03 芯片标注核查

Google 搜索返回跳转页，百度要求安全验证。Bing 未找到能核实晓星 MS-ST03 的直接资料。检索词及入口见 soc-search.py，依赖 beautifulsoup4，搜索页放在 cache/soc，仅用于人工核对。

[固件属性和网页摘录](logs/soc-sources.txt) 显示 V39 的 Vendor 和 ODM 增量版本均为 20240516。Vendor 标注 T616，ODM 写有 CHUWI Hi10_XPro_Pad。[驰为 2023 版规格](https://www.chuwi.com/ph/product/items/chuwi-hi10-xpro-2023/specs.html) 明列 T606、4GB、128GB，[产品介绍](https://www.chuwi.com/ph/product/items/chuwi-hi10-xpro-2023.html) 明列 Android 13。[论坛用户](https://forum.chuwi.com/t/56977) 报告的是 20230922 版本。未确认与 V39 相同。驰为的配置与晓星 2GB、32GB 有差异，不能据此认定两机同板。将 T606 作为工作假设，保留 T616 候选。

board6 的 cpufreq-clus1 引用 dvfs_bin。GPU 频点表无法独立识别实际芯片。hardware-probe.sh 已增加各 CPU 簇的只读频率核对，尚未在真机执行。参考 [T606](https://nanoreview.net/en/soc/unisoc-t606) 大小核均 1.6 GHz，[T616](https://nanoreview.net/en/soc/unisoc-tiger-t616) 大核 2.0、小核 1.8 GHz。固件限频会影响判断。以板级资料或芯片丝印进一步核验。
