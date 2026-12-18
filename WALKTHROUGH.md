# P3 · Discover a circuit by patching / 从替换实验发现回路

[Project brief · 项目说明](README.md)

## 1. Begin with four symbols · 从四个符号开始

[starter.py · 26](starter.py#L26)

Write down four symbols in order. A, B, X, A. Suppose a model gives B a higher score than X after seeing the final A. Change the first symbol to D and the advantage disappears. Which single internal value would you move from the original computation to recover the advantage? Mark your choice before inspecting the circuit.

依次写下 A、B、X、A。模型读到最后一个 A 后给 B 的分数高于 X。把第一个符号换成 D，优势消失。先猜从原计算搬回哪一个内部值，才能恢复 B 的优势。

## 2. Reserve two query identities · 留出两个查询符号

[solution.py · 13](solution.py#L13)

The generator lists every ordered selection of four distinct symbols from an alphabet of six. These give the query, the correct continuation, a distractor and the corruption. Multiply six by five by four by three to count the examples. Reserve all rows whose query identity is four or five. The search will never see these identities as queries.

从六个符号中依次选出四个互异符号，作为查询、正确续写、干扰项和破坏项。例数是六乘五乘四乘三。查询编号四和五全部留出，搜索时从未把它们当查询。

## 3. Inspect the cache · 缓存里有什么

[solution.py · 17](solution.py#L17)

The cache stores a value matrix, a key matrix and one query. Our first head copies the previous symbol into the current key. The second head compares each key to the final query and combines the values. This deliberately small construction lets us examine every available patch in a finite search without any estimated model weights.

缓存里有值矩阵、键矩阵和一个查询。第一个头把前一符号复制到当前键，第二个头比较每个键与最终查询并合并值。小型构造可以穷举所有候选替换，无需估计模型权重。

## 4. Trace the previous token · 追踪前词写入

[solution.py · 19](solution.py#L19)

Draw four columns labeled zero through three. In the value row, enter A, B, X, A. In the key row, enter a zero vector, A, B, X. Draw an arrow from the A in the first value column to the A in the second key column. The key associated with B carries information from the position before B.

画四列，编号从零到三。值行写 A、B、X、A，键行写零向量、A、B、X。从值行第一个 A 画箭头指向键行第二列的 A。与 B 关联的键携带前一位置的信息。

## 5. Distinguish two kinds of zero · 区分零向量和首个符号

[solution.py · 21](solution.py#L21)

Choose the integer zero for symbol A. Its representation is the first row of an identity matrix. It has a one in its first entry. The missing predecessor at the start of the sequence is an all zero vector. Accidentally using the representation of symbol zero for padding would create a false match for this particular query.

让 A 的编号为零，表示是单位阵首行，首项为一。序列开头缺失的前词用全零向量。若把编号零的符号当填充，这个查询就会出现额外匹配。

## 6. Compute the match scores · 计算匹配分数

[starter.py · 26](starter.py#L26)

Go to task one. Multiply the key matrix by the query vector. Every entry is zero or one because the symbols use distinct unit basis vectors. We want a match to receive nine times the attention weight of a mismatch. Pause and decide which multiplicative factor belongs on the scores before applying the exponential function.

第一题用键矩阵乘查询向量。由于符号用不同单位基向量表示，每项只有零或一。希望匹配的权重是失配的九倍。先想清指数运算之前应给分数乘什么系数。

## 7. Normalize across positions · 归一化到位置

[solution.py · 27](solution.py#L27)

Use the natural logarithm of nine. Its exponential gives nine, while the exponential of zero gives one. Subtract the largest score before exponentiating. That common shift cancels in the normalization. Sum over positions to obtain the denominator, then take a weighted average of the value rows. The result contains six scores, one for each possible continuation.

使用九的自然对数。它的指数是九，零的指数是一。取指数前减最大值，共同平移会在归一化中抵消。分母沿位置求和，再加权平均值行，得到六个续写分数。

## 8. Check the clean vector · 用整数验算

[test_project.py · 19](test_project.py#L19)

The clean attention weights before normalization are one, nine, one and one. Their sum is twelve. Symbol A occurs twice and gets two twelfths. B gets nine twelfths. X gets one twelfth. Subtract the score of X from the score of B. The clean gap is eight twelfths, or two thirds. Check the complete output vector too.

干净条件下未归一化权重是一、九、一、一，总和十二。A 出现两次，得到十二分之二。B 得十二分之九，X 得十二分之一。B 减 X 为三分之二。完整输出向量也要核对。

## 9. Rebuild the receiver · 重建破坏条件

[solution.py · 45](solution.py#L45)

Replace the first A with D and leave the last A untouched. The three available predecessors are now D, B and X. None matches the query. All four positions receive equal weight. Since B and X each occur once, their gap becomes zero. Notice that both a value and a key have changed even though we edited only one symbol.

把首个 A 改成 D，保留末尾 A。现有前词为 D、B、X，均与查询失配。四个位置等权，B 和 X 各出现一次，分差为零。改一个符号同时改变了一个值和一个键。

## 10. Separate the repair candidates · 区分两种修复

[starter.py · 32](starter.py#L32)

The two obvious repair candidates are the value at position zero and the key at position one. If we replace the value alone, all attention weights stay uniform. If we replace the key alone, the second value gains weight. Test these possibilities separately. Restoring the input symbol would change both variables and hide the distinction we care about.

两个明显的候选是零号位的值和一号位的键。只换值，注意力仍均匀。只换键，第二个值会增重。分别测试，若直接恢复输入符号就会同时改变两个变量。

## 11. Copy every buffer · 先复制缓存

[solution.py · 35](solution.py#L35)

Task two begins with a copy of every array in the receiver dictionary. A shallow dictionary copy leaves its NumPy arrays shared. If one trial changes a shared array, the next trial starts with a partial repair already in place. That can make a useless site appear sufficient. Write the copy operation before writing any replacement logic.

第二题先逐个复制受体字典中的数组。字典浅复制会共享 NumPy 数组。若某次试验修改共享数组，下次试验就从部分修复开始，可能把无效位置误判为充分。先写复制再写替换。

## 12. Replace a single row · 按位置替换

[solution.py · 37](solution.py#L37)

Parse the first character of each site as the buffer name. Convert the remaining characters to an integer row number. Copy that row from the donor into the new buffer. Leave the query fixed. Our candidate set therefore answers a precise question about key and value rows, conditional on this particular query and this particular way of corrupting inputs.

取位置名首字符作为缓存名，其余字符转成整数行号。从供体把该行复制到新缓存，查询固定。这里的候选集只回答特定查询和破坏方式之下的键值行问题。

## 13. Check memory isolation · 用别名测试隔离试验

[test_project.py · 25](test_project.py#L25)

Now run the cache isolation test. Compare each original array with a snapshot taken before patching. Also check whether the returned arrays share memory with the receiver. Equality at the moment of return cannot guarantee independence under a later write. This extra check matters if you plan to reuse the same cached activations across a long sweep.

运行缓存隔离测试。原数组与替换前快照逐一比较，并检查返回数组是否和受体共享内存。返回瞬间相等不能保证后续写入相互独立。重复利用缓存做大规模扫描时尤其需要这一步。

## 14. Fix the recovery denominator · 固定分母

[solution.py · 47](solution.py#L47)

Compute a score gap for the receiver, the donor and the patch. Subtract the receiver gap from the patched gap and divide by the donor gap minus the receiver gap. With our four symbol examples, a repair of one third would have a recovery fraction of one half. Always keep the raw gap next to this normalized score.

计算受体、供体和替换后的分差。替换后减受体，再除以供体减受体。本例若修复三分之一的分差，恢复比例就是二分之一。归一化分数旁应保留原始分差。

## 15. Break the denominator · 让分母失效

[test_project.py · 49](test_project.py#L49)

Change the corruption identity to the query identity. Both sequences are now identical. The donor and receiver gaps coincide and the recovery fraction is undefined. Look at the final unit test. It asks the code to raise an exception in this situation. Returning zero would silently equate an uninformative experiment with a measured failure to repair.

让破坏符号和查询相同，两个序列因此完全一致。分母为零，恢复比例无定义。最后的测试要求代码报错。若返回零，就会把无法提供信息的实验误作修复失败。

## 16. Start with the empty set · 先找空集

[starter.py · 51](starter.py#L51)

For task three, build a pool with eight entries. There are four positions for keys and four for values. Enumerate subsets in order of increasing size. Try the empty set first. It establishes the untouched baseline and catches a receiver cache that was already contaminated. Then move to the eight possible single row repairs.

第三题建八个候选，四个键、四个值。按集合大小递增枚举。先试空集，建立未处理基线，也能发现已被污染的受体缓存。接着试八种单行修复。

## 17. Collect all minimal solutions · 收集所有最小解

[solution.py · 59](solution.py#L59)

At a fixed size, retain a subset only if every training example reaches full recovery within tolerance. Collect every passing subset of that size before stopping. An early return inside the candidate loop could make a nonunique explanation look unique. Record both the search space and the tolerance so a second researcher can repeat the claim.

在同一大小内，只有全部训练样本在容差内完全恢复才保留候选。收集这一大小的所有通过者再停止。若在候选循环内提前返回，就会把多解误说成唯一。记录搜索空间和容差。

## 18. Read the winning site · 解释唯一单点

[reference.json · 8](reference.json#L8)

The search returns one singleton, the key at index one. The winning position carries the previous token into the comparison that weights the current value. Restoring that row recovers the large attention weight on B. The actual first value can remain D. A complete repair of the selected gap leaves other parts of the computation visibly changed.

搜索只找到一号位的键。它把前词带入当前值的权重比较，恢复这行便恢复了 B 的高权重。第一个值可以仍然为 D。选定分差完全恢复时，计算的其他部分依旧可以不同。

## 19. Evaluate held-out symbols · 换用留出符号

[solution.py · 75](solution.py#L75)

Freeze the candidate list. Now use the one hundred and twenty held out pairs. Neither query identity appeared in the search as a query, although both could have appeared in other roles. Explain this distinction in your writeup. We are testing transfer across roles in a known alphabet. An unseen alphabet would require a different evaluation.

冻结候选，在一百二十个留出配对上评估。两个查询编号从未作为查询参与搜索，但可能出现在别的角色中。报告说明测试的是已知字母表里的角色迁移，未见字母表需要另一种评估。

## 20. Name the negative controls · 给阴性对照命名

[reference.json · 14](reference.json#L14)

Check the two control sites. The key at index two is unchanged between caches, so its transplant is a sham operation. The value at index zero actually differs, yet moving it has no impact on the gap between B and X. These two zeros have distinct explanations. State both before calling either site irrelevant.

二号位键在两份缓存中相同，替换是空操作。零号位的值确实不同，但替换不影响 B 与 X 的分差。两个零的原因不同，在称某位置无关前先写明两种解释。

## 21. Create competing continuations · 安排冲突的续写

[solution.py · 67](solution.py#L67)

Construct a fifth position. The sequence now reads A, B, A, X, A. Two keys match the last query. Each receives weight nine before normalization. Three other positions each receive one. Divide nine by twenty one for both B and X. Their tie exposes the limit of an equality based attention rule with no preference for recency.

改成五个位置 A、B、A、X、A。两个键匹配最终查询，各得未归一化权重九，另外三位各一。B 和 X 都得二十一分之九。打平暴露了纯相等匹配缺乏近因偏好的局限。

## 22. Change a competing key · 改变一个竞争键

[solution.py · 69](solution.py#L69)

Design the next intervention without changing a value. Replace only the key associated with X by a mismatching vector. Weights now sum to thirteen. B receives nine thirteenths and X receives one thirteenth. Check whether the gap becomes eight thirteenths. This experiment directly tests whether competition for the same query explains the tie.

保持值不变，只把 X 对应的键换成失配向量。权重和变成十三，B 得十三分之九，X 得十三分之一。检查分差是否为十三分之八。这能直接检验竞争同一查询是否解释了打平。

## 23. Reverse the transplant · 交换方向

[solution.py · 42](solution.py#L42)

Swap donor and receiver on a clean example and transplant the corrupted key into the clean state. Our mechanism predicts a gap drop of two thirds. This reverse experiment probes necessity under one particular replacement. Compare it to replacing the key by a zero vector, and write down which property of the matching rule makes those outcomes agree.

交换供体和受体，把破坏后的键放入干净状态，预期分差下降三分之二。这在指定替换下检验必要性。再换成零向量，说明相等匹配的什么性质使两个结果一致。

## 24. Move to a trained head · 把结论带到真实头

[test_project.py · 40](test_project.py#L40)

For the final study, select a trained attention head on separate discovery sequences. Freeze the token positions and the target score before testing new sequences. Carry out key only, value only and competing predecessor interventions. If the value patch restores the gap just as reliably, withdraw the unique key repair claim for that head and report both pathways.

最后在独立探索序列上选一个训练过的头，冻结位置和目标分数再测试新序列。分别替换键、值和竞争前词。若换值同样稳定地恢复分差，就撤回该头唯一键修复的说法并报告两条路径。
