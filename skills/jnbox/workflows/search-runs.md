# Workflow: 搜索历史运行

`flow runs` 已支持服务端 input/output 子串搜索。不要逐条 N+1 拉 logs，也不要直接 curl 内部日志接口。

## 按输入或输出搜索

```bash
jnbox flow runs <flowId> --since-hours 24 --search-input 'target-account' \
  --limit 100 --format json

jnbox flow runs <flowId> --since-hours 24 --search-output 'timeout' \
  --status failed --limit 100 --format json
```

搜索是内容子串匹配。结果超过一页时，把输出中的 `page.nextCursor` 传给下一次 `--cursor`，不把第一页当完整结果。

## 看命中的单次运行

```bash
jnbox flow logs <runId> --format json
jnbox flow diagnose <runId> --format json
jnbox flow logs <runId> --node <nodeId> --format json
```

## 当前页结构化筛选

```bash
jnbox flow runs <flowId> --since-hours 24 --limit 100 --format json \
  --jq '{items:(.items | sort_by(-.costTime) | .[:10]),page}'

jnbox flow runs <flowId> --since-hours 24 --limit 100 --format json \
  --jq '{counts:(.items | group_by(.status) | map({status: .[0].status, count: length})),page}'
```

完成时报告时间窗、搜索条件、分页范围、命中数和关键 runId。没有命中只能说明当前范围内没有结果，不能推断用户从未执行。
