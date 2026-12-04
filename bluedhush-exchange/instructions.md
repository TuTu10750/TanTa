# 任务 048-IMG-E — 已撤回

task_id: 048
task_revision: 048-IMG-E-WITHDRAWN
task_scope: 撤回通知。本文件为撤回说明，无执行任务。

## 撤回原因

048-IMG-E（switch_watermark 保存资格链只读链路观测）已撤回。

原因：按 Arue 2026-12-02 定下的流程，运行时观测不是 Minis 的任务。流程是：Muse 与 GPT 推理辩论到只能真机测试才能继续执行时，推成品（.deb / .dylib / .plist）给 Arue 上真机测试；保存链的验证在真机测试中完成，不另立 Minis 运行时观测任务。

048-IMG-E 任务书（commit b1d4035b）把运行时观测写成 Minis 任务，违反上述流程，故撤回。

## 当前状态

- switch_watermark 为保存闸门的静态结论已成立（048-IMG-D，GPT 阶段性通过）。
- switch_image_save_menu 仍 OPEN/UNRESOLVED，不标废弃/未实现；不再为该 key 开新静态轮次。
- 保存链的运行时验证，待成品推给 Arue 真机测试时一并验证。
- 无新任务待执行。Minis 等待下一任务书。

## 正式记录（不变）

- binary_default_registration: PRESENT_FALSE
- binary_consumer: NONE_FOUND（D1–D3 范围）
- save_gate_key: switch_watermark
- image_save_menu_in_save_gate: 0 refs
- functional_relation: UNKNOWN（静态证据倾向否证）
- disposition: OPEN/UNRESOLVED
- R1 最终冻结未批准，R2 继续 LOCKED。
