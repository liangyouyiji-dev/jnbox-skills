# Workflow: 统计与审计

## 运行量统计

### 单 Flow

```bash
jnbox flow stats <flowId> --since-hours 24 --format json \
  --jq '{totalCount,successCount,failCount,runningCount,terminatedCount,breakCount}'
```

`flow-stats-output` 返回当前时间窗的累计值。成功率由 `successCount / totalCount` 计算；`totalCount=0` 时报告“无运行”，不伪造 0% 或 100%。

### 多 Flow 对比

使用 [jq 示例：跨命令统计](../reference/jq-recipes.md#跨命令统计)：先保存 Flow 数组，再由外部 jq 逐行展开 ID，组合各 Flow 的统计结果。不要把 jnbox 内置 --jq 的多结果数组当作 JSON Lines。

### 客户端按小时聚合

`flow stats` 没有 `--by` 参数。需要小时粒度时拉取 runs，先按 `startTime` 排序再分组：

```bash
jnbox flow runs <flowId> --since-hours 24 --limit 100 --format json \
  --jq '.items | sort_by(.startTime)
        | group_by(.startTime / 3600000 | floor)
        | map({hourEpochSeconds: (.[0].startTime / 3600000 | floor * 3600), count: length})'
```

结果超过一页时用响应中的 `page.nextCursor` 和 `--cursor` 逐页获取后再聚合，不把单页当全量。

## 审计日志

### 查列表和详情

```bash
jnbox audit list --trace-id <traceId> --format json \
  --jq '{list,totalCount,pageIndex,pageSize}'

jnbox audit list --by alice --from 2026-06-08 --page-size 100 --format json \
  --jq '{list,totalCount,pageIndex,pageSize}'

jnbox audit show <auditId> --format json
```

`audit list` 返回分页对象 `{list,totalCount,pageIndex,pageSize}`，不当作裸数组。按资源或操作过滤时使用当前 `audit list --help` 中的 `--ref-type/--ref-id/--op-type`。没有查到记录只能说明当前条件和时间窗无结果。

### CSV 导出

```bash
jnbox audit export --from 2026-06-01 --to 2026-06-30 \
  --output /tmp/audit.csv
```

`audit export` 是 `risk=local-write`，只写明确的本地路径。

### traceId 边界

每次 CLI 调用会生成自己的 canonical traceId。不假设一次 Agent 会话内多条命令共用 traceId，也不通过手工注入环境变量改写来源归因。已知 traceId 时优先用 `audit list --trace-id` 精确反查该次资源操作；跨 trace 的多命令审计再使用时间窗、用户、`refType/refId` 和 `opType` 联合筛选。

## 完成口径

报告：

- 时间窗、页码范围、总数和各状态数。
- 成功率的分子/分母，以及是否存在明显失败峰值。
- 审计条件、命中用户/资源/操作和导出路径。
