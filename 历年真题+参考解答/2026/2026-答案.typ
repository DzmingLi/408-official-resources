// 官方来源：2027年计算机考试大纲.pdf，书内第86～91页（PDF第91～96页）。
#import "../../template.typ": exam, subquestions, answer-key
#show: exam.with(year: 2026, subject: "计算机学科专业基础", code: "408", solutions: true)
#set document(title: "2026年计算机学科专业基础试题参考答案")
#let answer-counter = counter("2026-answer-question")
#let answer-question(body) = context {
  answer-counter.step()
  let label = box(width: 1em, align(right, answer-counter.display("1.")))
  block(sticky: true)[#label#h(1em)【答案要点】]
  block(inset: (left: 2em), body)
}

= 一、单项选择题

#answer-key(columns: 5, stroke: none, align: left,
  [1．A], [2．D], [3．C], [4．B], [5．D],
  [6．D], [7．B], [8．D], [9．B], [10．A],
  [11．A], [12．C], [13．A], [14．B], [15．A],
  [16．D], [17．A], [18．C], [19．A], [20．A],
  [21．D], [22．C], [23．C], [24．D], [25．D],
  [26．A], [27．C], [28．C], [29．D], [30．B],
  [31．D], [32．D], [33．B], [34．D], [35．B],
  [36．B], [37．B], [38．A], [39．C], [40．D],
)

= 二、综合应用题

#answer-counter.update(41)

#answer-question[
#subquestions(allow-oversize: true)[
+ 算法的基本设计思想

  按照在二叉搜索树中查找目标 $k$ 的方法，从根开始沿着某条向下的路径进行查找。若当前结点中的关键字值与 $k$ 相等，则结果只包含一个结点，差值的绝对值为 0。不相等时，结果最多包含两个结点，差值的绝对值大于 0。

  对于不相等的情况，若当前结点中的关键字值大于 $k$，则结果只可能是当前结点或／及左子树中的结点，此时沿 left 指针继续查找。若当前结点中的关键字值小于 $k$，则结果只可能是当前结点或／及右子树中的结点，此时沿 right 指针继续查找。直到遇到空指针时为止。

+ 算法实现

  #block(stroke: (dash: "dotted", thickness: 0.045em), inset: 0.5em, breakable: true)[
  ```c
  void searchX(BTree root, int k)
  {
      BTree p = root, pmin1, pmin2;
      int min = MAX; // MAX 为能表示的整型最大值
      if (p == NULL) return; // 若为空树，则返回
      while (p != NULL)
      {
          if (p->data == k) // 结果只包含一个结点
          {
              min = 0;
              printf("差值绝对值 = %d 结点 = %d\n", min, p->data);
              return;
          }
          // 出现差值绝对值更小的结点
          else if (abs(p->data - k) < min)
          {
              min = abs(p->data - k);
              pmin1 = pmin2 = p;
          }
          // 出现另一个差值绝对值为 min 的结点
          else if (abs(p->data - k) == min)
              pmin2 = p;
          // data > k 时继续查找左子树，data < k 时继续查找右子树
          if (p->data > k)
              p = p->left;
          else
              p = p->right;
      }
      if (pmin1->data != pmin2->data)
          printf("差值绝对值 = %d 结点1 = %d 结点2 = %d\n",
                 min, pmin1->data, pmin2->data);
      else
          printf("差值绝对值 = %d 结点 = %d\n", min, pmin1->data);
      return;
  }
  ```
  ]
]
]

#answer-question[
#subquestions(allow-oversize: true)[
+ 不能得到 2，3，1，6，4，7，5，9，8。能得到 2，3，1，5，6，7，4，9，8。
+ 当 $P_j < P_k < P_i$ 时，$P_1, P_2, dots.c, P_n$ 不是可能的出栈序列。
+ $n=4$ 时可以得到的以 2 开头的出栈序列的个数是 5。
+ $n=k$ 时可以得到的以 1 开头的出栈序列的个数是 $M$。可以得到的以 2 开头的出栈序列的个数是 $M$。可以得到的所有出栈序列的个数是 $(4k - 2)/(k + 1) M$。
]
]

#answer-question[
#subquestions(allow-oversize: true)[
+ 主存单元的宽度是 8 位，通用寄存器的宽度是 16 位。
+ op1 和 op2 的编码可以相同。op2 和 op3 的编码不可以相同。
+ R2 的内容是 9BCEH，R9 的内容是 F001H。
+ ① 处为 1110，② 处为 0000 0100，③ 处为 1111 1011，④ 处为 0000 0000 0010。
]
]

#answer-question[
#subquestions(allow-oversize: true)[
+ ① 和 ② 处是多路选择器。
+ ExtOp 至少有 2 位。因为至少需要定义 3 种位扩展情况，故 ExtOp 至少需要 2 位编码。
+ 取指周期中 MARsrc = 0、ALUAsrc = 0、ALUBsrc = 01、RegWr = 0。
+ 左移指令执行周期中 ALUBsrc = 10、RegWsrc = 1、RegDst = 1、RegWr = 1。

  ExtOp 可以与 M 型指令的 ExtOp 取值相同。

  因为左移指令中 num 为 $"IR"_(7 tilde 4)$，扩展器对 $"IR"_(11 tilde 0)$ 采用符号扩展还是零扩展，都不会影响 $"IR"_(7 tilde 4)$，故左移指令执行时 ExtOp 取值可任意，因此可以与 M 型指令的 ExtOp 取值相同。
]
]

#answer-question[
#subquestions(allow-oversize: true)[
+ 时钟中断发生了 22 次，CPU 调度发生了 7 次。

  第一次执行 P1、P3、P4 的时刻分别是 90 ms、140 ms、20 ms。
+ CPU 调度次数减少。系统开销增加。
]
]

#answer-question[
#subquestions(allow-oversize: true)[
+ file 的索引结点存放在磁盘的 $floor(1000/(4096 \/ 128)) + 100 = 131$ 号盘块中。

  访问 file 中偏移地址为 21460 的一个字节数据，最多需要访问 2 个盘块。

  该文件系统在足够大的磁盘中最多能创建 $4096 times (4096 \/ 128) = 128 "K" = 131 thin 072$ 个文件。
+ 将盘块位图中 dir1 占用的盘块所对应的位修改为 0、将盘块位图中 file 占用的盘块所对应的位修改为 0、将盘块位图中 file 索引结点中的一次间接地址指向的盘块所对应的位修改为 0，将索引结点位图中 dir1 的索引结点（201）所对应的位修改为 0，将索引结点位图中 file 的索引结点（1000）所对应的位修改为 0，删除目录文件 dir 中与 dir1 对应的目录项。
]
]

#answer-question[
#subquestions(allow-oversize: true)[
+ 建立 TCP 连接过程需要 3 次握手。

  C 收到的 SYN = 1、ACK = 1 的 TCP 段的确认序号 `ack_seq` = 1001。
+ 拥塞窗口增加到 3 MSS = 1 500 B。发送窗口设置为 2 MSS = 1 000 B。
+ 释放 TCP 连接过程需要 4 次挥手。

  C 收到的最后一个 TCP 段的 `seq` = 2001、`ack_seq` = 3002、FIN = 1。
+ C 确认 $S_i$ 已成功接收到文件的时间是 $4 times 5 "ms" = 20 "ms"$。
]
]
