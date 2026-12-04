# 公众号留言待审清单

让 Agent 阅读一批公众号留言和你确认过的活动资料，通过 jnbox 生成编辑待审清单。编辑可以逐条核对原留言、回复草案和材料依据，再决定回复、转人工或无需回复。

这个社区阅读室样例使用 6 条合成留言。在锦囊匣调试时，流程返回了 2 条待审回复、3 条待人工核实和 1 条无需回复建议。练习产生 0 条对外回复。

| 读者留言 | 待审结果 | 编辑核对的内容 |
| --- | --- | --- |
| 几点可以进来？ | 您好，阅读室周六上午 10 点开放。 | 活动资料明确周六 10:00 开放 |
| 我想带孩子来，需要预约吗？ | 您好，活动无需预约，当天到场登记即可。 | 活动资料注明到场登记 |
| 能不能帮我查一下上周的报名情况？ | 转人工 | 工作人员需要核对报名记录 |
| 谢谢，期待活动！ | 建议无需回复 | 一般致谢留言 |
| 这次还有停车券吗？ | 转人工 | 没有已确认的停车资料，待审清单里没有回复草案 |
| 我有一项现场安排要和工作人员确认。 | 转人工 | 编辑需要进一步核实 |

### 给 Agent 的试用任务

> 请根据我提供的已核对活动资料整理这批脱敏留言。每条拟回复列出支持它的资料编号。需要专人核实或资料缺失的留言转人工。请保留原留言，生成编辑待审清单，等我核对拟回复和依据。

[查看官网留言待审样例](https://liangyouyiji.com/cases/wechat-official-account?utm_source=github&utm_medium=agent_skill&utm_campaign=comment_review#comment-review) · [预约用一批脱敏留言试做](https://liangyouyiji.com/contact?service=wechat-comment-review&utm_source=github&utm_medium=agent_skill&utm_campaign=comment_review)

## 代运营交付时怎样核对

用一篇稿件和一批脱敏留言试做。编辑把本次稿件、目标公众号、客户确认过的资料和交付日期交给 Agent。Agent 通过 `jnbox` 回查草稿、已发表文章和留言处理结果，运营负责人在工作台核对后再交给客户。

| 客户要核对什么 | 交付记录填什么 |
| --- | --- |
| 草稿是否准备好 | 公众号、稿件标题、封面和同一条草稿的回查记录。 |
| 文章是否已经发表 | 确认后再提交发表。只有在公众号回查到已发表结果时才填文章链接。仍在处理中就写待回查。 |
| 留言还有哪些待处理 | 按稿件拆分待审回复、转人工和建议无需回复三类。每条待审回复保留资料依据，转人工事项由运营负责人分配。 |

上面的 6 条留言可以直接用作这次交接练习。编辑应收到 2 条待审回复、3 条待人工核实和 1 条无需回复建议。练习阶段对外已回复数为 0，未提供发表回查结果的文章链接留空。

> 请先核对本次试做的目标公众号和稿件。用 jnbox 回查已经获准查看的草稿和发表状态，再按已确认的活动资料整理这批留言。输出一份交付记录，列出草稿回执、已回查到的发表链接、待审回复和转人工事项。结果缺失写待核实，生成记录后等我确认。

[预览一篇样稿](https://liangyouyiji.com/cases/wechat-official-account?utm_source=github&utm_medium=agent_skill&utm_campaign=operator_handoff#draft-preview) · [预约协助试做一篇](https://liangyouyiji.com/contact?service=wechat-draft&utm_source=github&utm_medium=agent_skill&utm_campaign=operator_handoff)
