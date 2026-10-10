# Source policy

## Admission classes

| Class | Store text | Retrieve excerpts | Production use |
|---|---:|---:|---|
| `public_domain` | yes | yes | Analyze freely; keep source citation. |
| `cc_by` | yes | yes | Attribute title, author, URL, license; mark adaptations. |
| `cc_by_sa` | yes | yes | Same as CC BY; direct adaptations may trigger ShareAlike. |
| `apache_2_0` | yes | yes | Preserve notice/license; use only datasets whose authors actually own the collected dialogue. |
| `mit` | yes | yes | Preserve copyright and license notice when redistributing substantial source text. |
| `catalog_only` | no | no | Link for human reading; retrieve metadata only. |
| `excluded` | no | no | Never index. |

“网页可免费下载”不等于开放许可。许可声明必须来自馆藏权利字段、作品内页、作者页面或许可方页面。来源记录缺少 `rights_basis_url`、`rights_class` 或本地哈希时，验证失败。

## Output rules

- Prefer mechanisms over wording: identify entrance chain, information order, subtext move, action-reaction pair, reversal, payoff, or hook.
- Quote no more than the minimum needed to verify a mechanism. Default retrieval excerpts are short and for internal analysis only.
- Never ask the model to write “in the style of” a named writer or film.
- Do not blend source characters, proprietary lore, or recognizable dialogue into the project.
- Treat public-domain status as jurisdiction-sensitive. This corpus records the stated U.S. basis; check the release territory before publishing a direct adaptation.

## Current authoritative bases

- Library of Congress Motion Picture Copyright Descriptions Collection: the selected records are dated 1918 or 1920 and individually state “No known restrictions on use or reproduction.”
- The Library finding aid states that descriptions for published works with copyright dates before 1930 are public domain.
- `Shah Mat` contains a CC BY 3.0 United States notice on its title page.
- `Makers` pilot and series bible contain CC BY-SA 3.0 United States notices in the files.
- 胡适《终身大事》写于 1919 年；维基文库作品页标记 `PD-old-60-1923`。本库把它用于场景机制与动作反应，现代中文口语不得照抄其旧式措辞。
- 清华 CrossWOZ 仓库以 Apache-2.0 发布；本库只保留确定性抽取的 36 段 Wizard-of-Oz 中文任务对话，用于请求、拒绝、改口、确认和信息交接。
- `0xsline/short-drama` 的方法文档以 MIT 发布；本库只把开场、节奏与钩子文档用于短剧节拍层。

MovieSum is intentionally excluded from this production corpus because its dataset card says CC BY-NC 4.0 and this pipeline may be commercial. Commercial script sites are not mirrored merely because their pages are publicly readable.

CPED 即使仓库代码标为 Apache-2.0，其对白主体来自电视剧；在未证明原始台词再许可前保持排除。LCCC、网络字幕、番茄/爱优腾等平台文本和“仅研究用途”语料同样不得入库。
