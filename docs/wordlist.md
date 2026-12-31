# 词表组合 · 双段地名

配套容器为[潮汐航线](../flag-wordlist/README.md)。在模板仓库运行 `./flag-wordlist/preview.sh` 即可试玩。题面中的港名和后台派发 Flag 的词表各自独立。

本例将颜色、动物和地貌组成两个短语，中间用下划线分隔。同名槽位复用同一份候选词表，每次出现时按位置取词，两段可以不同，也可能选中相同的词。

## 后台填写

在「Flag 预演」选择「词表组合」(`wordlist`)，判题方式选「精确匹配」，勾选「区分大小写」。

**第一步**　将这一行粘贴到「词表模板」(`template`)。只保留槽位的花括号，外层标识由平台补齐。

```text
{color}-{animal}-{place}_{color}-{animal}-{place}
```

**第二步**　点击「同步模板槽位」。在「词表配置」(`wordlists`) 的三个输入框中分别粘贴对应的一行。空格或换行均可分词，无需逗号或引号。

### `color` · 颜色

```text
amber azure coral cream cyan gold green ivory jade lilac navy olive plum red silver teal
```

### `animal` · 动物

```text
bear crane deer eagle fox gecko heron ibis koala lynx otter panda raven seal tiger wolf
```

### `place` · 地貌

```text
arch bay cliff delta dune field grove hill isle lake mesa oasis peak reef ridge vale
```

**第三步**　每个输入框应显示 16 个词。六个取词位置共有 `16⁶ = 16,777,216` 种组合。样本数选 3，点击「实时预演」，检查每行格式通过，且两段分别符合颜色、动物、地貌的顺序。

## 换成自己的词表

- 槽位名使用小写英文字母、数字或下划线。每个槽位至少 2 个不重复的词，关闭大小写区分时也要按忽略大小写的方式去重。
- 词条使用可打印 ASCII 字符，不含空白和花括号。按每个位置的最长词计算，加上固定分隔符后内部内容不能超过 100 个字符。
- 组合空间至少为 65,536。只保留本例的一段会降到 `16³ = 4,096`，需要增加取词位置或候选词。组合数不保证不同实例的结果绝不重复。

预演通过后，在动态题的「Flag 规范」中填写同一模板和三份词表。题目镜像无需携带词表。

[返回模板与后台录题指南](../README.md)
