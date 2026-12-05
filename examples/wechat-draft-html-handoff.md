# 已经排好版的公众号稿，怎样交给 Agent 入草稿箱

把现有编辑器导出的 HTML 正文、标题和封面素材交给 Agent。它通过 jnbox 在指定公众号建一篇草稿，再按同一条草稿回查。编辑可以核对标题、封面和微信实际返回的正文，并在公众号草稿箱检查手机预览。

先用[合成样稿](wechat-draft-format.sample.html)练习。样稿包含小标题、引用、表格和代码块。你也可以在自己的编辑器中导出同样一小段 HTML，按下面的方法准备一次交接。正文图片需要先通过目标公众号的正文图片上传动作取得链接，封面需要使用同一公众号的永久素材。

## 准备一篇草稿

把下面这段任务交给运行 jnbox 的 Agent。首次试做可请公众号管理员在工作台核对授权。

> 我已经准备好标题、正文 HTML、目标公众号和封面名称。请用 jnbox 从目录核对「新建图文草稿」和「获取草稿详情」的当前合同，并核对两项动作都能使用我确认的同一公众号账号。请先给我看准备提交的正文和封面。等我确认后只创建一篇草稿，用返回的草稿 media_id 回查详情。把标题、封面和正文差异交给我确认，流程到回查结束。

## 在本地核对交接结果

下载[本地检查脚本](wechat-draft-html-check.py)。这个命令只生成请求文件，示例封面 ID 是占位值。准备真实试做时请替换为经管理员核对的封面素材 ID。

```bash
python3 wechat-draft-html-check.py prepare wechat-draft-format.sample.html \
  --title '周六设备保养课' --cover sample_cover_media_id > draft-input.json
```

得到读取同一条草稿的 `jnbox action run … --format json` 正常输出后，在本地运行下面的命令。使用实际提交时保存的 `draft-input.json`。

```bash
python3 wechat-draft-html-check.py compare draft-input.json draft-readback.json
```

脚本逐项检查标题、封面 ID 和正文，并列出完全消失的 HTML 标签及图片链接是否变化。即使标签都在，只要样式或空白发生改变，正文摘要也会不同。请在公众号草稿箱核对实际显示，尤其是表格、图片、代码块和暗色模式。详情结果缺少正文时，可直接在有权限的草稿箱检查。

## 核对「阅读原文」能否回到自己的博客

如果同一篇文章先发在博客，把文章的永久链接交给 Agent。它通过 jnbox 准备草稿时把链接填进 `Body.articles[0].content_source_url`。以下命令生成供编辑核对的请求文件，`example.com` 是样例域名。

```bash
python3 wechat-draft-html-check.py prepare wechat-draft-format.sample.html \
  --title '周六设备保养课' --cover sample_cover_media_id \
  --source-url 'https://example.com/notes/equipment?from=wechat#details' > draft-input.json
```

草稿回读后运行上一节的 `compare`。`fieldsUnchanged.content_source_url` 为 `true` 表示回读链接与提交值逐字一致，包括查询参数和页面定位。链接被改动或回读缺字段会得到 `false`，可由编辑在公众号草稿箱核对实际目标。

这份样稿已按正式目录的两项 v1 动作合同核对请求和响应，并用合成回执验证正文和原文链接的差异。请在授权公众号的草稿箱核对实际显示和跳转。

[查看公众号草稿案例](https://liangyouyiji.com/cases/wechat-official-account?utm_source=github&utm_medium=agent_skill&utm_campaign=wechat_html_handoff#draft-preview) · [预约用现有稿件试做](https://liangyouyiji.com/contact?service=wechat-draft&utm_source=github&utm_medium=agent_skill&utm_campaign=wechat_html_handoff)
