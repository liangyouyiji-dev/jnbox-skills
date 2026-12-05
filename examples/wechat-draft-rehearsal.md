# 用 6 points 试跑一篇公众号稿件

让 Agent 通过 jnbox 把一篇纯文本稿做成公众号图文预览，在工作台核对标题、正文和封面字段。合成稿和示例封面就能完成这次练习。

1. [免注册预览和修改示例稿](https://liangyouyiji.com/cases/wechat-official-account#draft-preview)。
2. [注册后打开「公众号稿件预览」方案](https://jnbox.liangyouyiji.com/register?redirect_path=%2Fsolution-market%2Fsolution_JzuwkkJLggzBqIKd1ZnENy)，安装到自己的工作区。
3. 把下面的任务和输入交给 Agent。查看运行记录，核对标题「周六门店开放日」、两段正文以及原样返回的封面字段 `example_cover_media_id`。

> 用 jnbox 在当前工作区找到刚安装的「公众号稿件预览」，核对流程和可用额度。用这份 JSON 正式运行一次，把预览结果和运行记录带回来给我核对。

```json
{
  "manuscript": "周六门店开放日\n\n欢迎来店体验咖啡 & 手作。\n签到从上午十点开始。\n\n欢迎在评论里告诉我们你最想试哪一项。",
  "coverMediaId": "example_cover_media_id"
}
```

2026 年 12 月 5 日，锦囊匣官方测试工作区用方案 1.0.0 和上述输入正式运行一次。预览结果保存为运行记录，赠送额度减少 **6 points**。此次用量来自一个排版节点，适用于这次合成稿练习。实际公众号授权、写草稿和发表的用量按各自运行记录核对。

[核对当前 points 价目与套餐](https://liangyouyiji.com/pricing#node-prices) · [预约用自己的公众号试做一篇](https://liangyouyiji.com/contact?service=wechat-draft)

## 接入真实公众号后怎样验收

请账号管理员授权，并选择一篇已经审定的稿件及封面。让 Agent 通过 `jnbox` 建立草稿并查回标题、正文、封面与草稿标识，编辑可在工作台核对目标公众号和最终稿。

1. **核对后确认发布。** 编辑明确确认本次发布后，Agent 提交已核对的草稿，并保留返回的发布任务标识。
2. **查回文章链接。** 发布是异步任务。Agent 用同一发布任务标识查询进度，成功后把文章标识和链接交回编辑。遇到超时或结果未明时，先查任务状态。
3. **验收一批留言。** 选择已授权且支持留言的目标文章。让 Agent 查回留言，附上拟答和依据，将需要判断的留言交编辑。由编辑确认选中的回复后再执行。

[预约协助接入并验收一篇](https://liangyouyiji.com/contact?service=wechat-draft&utm_source=github&utm_medium=owned_repository&utm_campaign=wechat_first_published_article)
