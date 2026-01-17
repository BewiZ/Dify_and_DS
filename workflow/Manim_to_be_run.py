from manim import *
import heapq

# 霍夫曼树节点类
class HuffmanNode:
    def __init__(self, char, freq):
        self.char = char  # 如果是内部节点，则为 None
        self.freq = freq
        self.left = None
        self.right = None
        self.code = ""  # 用于存储编码
    
    # 用于堆排序的比较
    def __lt__(self, other):
        return self.freq < other.freq

# 示例数据
freq_map = {'A': 5, 'B': 9, 'C': 12, 'D': 13, 'E': 16, 'F': 45}

class Scene1_TitleAndProblem(Scene):
    def construct(self):
        # 设置背景为白色
        self.camera.background_color = WHITE
        
        # 1. 标题动画
        title = Text("霍夫曼编码：最优前缀码", font="SimHei", color=BLACK, font_size=48)
        subtitle = Text("一种贪心算法的经典应用", font="SimHei", color=BLUE_D, font_size=32)
        subtitle.next_to(title, DOWN, buff=0.5)
        
        self.play(Write(title, run_time=2))
        self.play(FadeIn(subtitle, shift=DOWN))
        self.wait(1)
        
        # 2. 问题引入
        problem_text = Text(
            "问题：如何为一组已知频率的字符设计二进制编码，\n使得编码后的总长度最短？",
            font="SimHei", color=BLACK, font_size=28
        )
        problem_text.next_to(subtitle, DOWN, buff=1)
        
        prefix_code_text = Text(
            "要求：前缀码（任何字符的编码都不是另一个字符编码的前缀）",
            font="SimHei", color=RED, font_size=24
        )
        prefix_code_text.next_to(problem_text, DOWN, buff=0.5)
        
        self.play(FadeIn(problem_text, shift=UP))
        self.wait(1)
        self.play(FadeIn(prefix_code_text, shift=UP))
        self.wait(2)
        
        # 3. 展示固定长度编码作为对比基线
        fixed_code_title = Text("固定长度编码示例（3位编码）：", 
                               font="SimHei", color=BLACK, font_size=28)
        fixed_code_title.to_edge(UP, buff=1.5)
        
        # 创建固定编码表
        chars = ['A', 'B', 'C', 'D', 'E', 'F']
        freqs = [5, 9, 12, 13, 16, 45]
        fixed_codes = ['000', '001', '010', '011', '100', '101']
        
        # 创建表格
        table = VGroup()
        for i, (char, freq, code) in enumerate(zip(chars, freqs, fixed_codes)):
            char_text = Text(char, font="SimHei", color=BLACK, font_size=24)
            freq_text = Text(f"{freq}", font="SimHei", color=BLACK, font_size=24)
            code_text = Text(code, font="SimHei", color=BLUE_D, font_size=24)
            
            row = VGroup(char_text, freq_text, code_text).arrange(RIGHT, buff=1)
            row.shift(DOWN * i * 0.7)
            table.add(row)
        
        table.move_to(ORIGIN)
        
        # 添加表头
        header = VGroup(
            Text("字符", font="SimHei", color=BLACK, font_size=24),
            Text("频率", font="SimHei", color=BLACK, font_size=24),
            Text("编码", font="SimHei", color=BLACK, font_size=24)
        ).arrange(RIGHT, buff=1)
        header.next_to(table, UP, buff=0.5)
        
        # 计算总长度
        total_bits = sum(freq * 3 for freq in freqs)
        total_text = Text(f"总编码长度: {total_bits} 比特", 
                         font="SimHei", color=RED, font_size=28)
        total_text.next_to(table, DOWN, buff=1)
        
        # 逐步显示
        self.play(
            FadeOut(title),
            FadeOut(subtitle),
            FadeOut(problem_text),
            FadeOut(prefix_code_text)
        )
        self.play(Write(fixed_code_title))
        self.play(Create(header))
        self.play(LaggedStart(*[Create(row) for row in table], lag_ratio=0.2))
        self.play(Write(total_text))
        self.wait(2)
        
        # 保存总长度用于后续对比
        self.fixed_total_bits = total_bits
        
        # 过渡到下一个场景
        transition_text = Text("现在让我们看看霍夫曼编码如何做得更好...", 
                              font="SimHei", color=BLUE_D, font_size=28)
        transition_text.next_to(total_text, DOWN, buff=1)
        self.play(Write(transition_text))
        self.wait(2)

class Scene2_BuildHuffmanTree(Scene):
    def construct(self):
        self.camera.background_color = WHITE
        
        # 创建节点对象列表
        nodes = []
        for char, freq in freq_map.items():
            node = HuffmanNode(char, freq)
            nodes.append(node)
        
        # 步骤1：显示初始化森林
        self.show_initial_forest(nodes)
        
        # 步骤2-3：构建霍夫曼树
        self.build_huffman_tree_animation(nodes)
    
    def show_initial_forest(self, nodes):
        # 标题
        title = Text("步骤1：初始化森林 - 每个字符作为独立的树节点", 
                    font="SimHei", color=BLACK, font_size=32)
        title.to_edge(UP, buff=0.5)
        self.play(Write(title))
        
        # 创建节点可视化
        node_vgroups = []
        for i, node in enumerate(nodes):
            # 创建节点圆圈
            circle = Circle(radius=0.4, color=BLUE, fill_opacity=0.2)
            
            # 字符和频率文本
            char_text = Text(node.char, font="SimHei", color=BLACK, font_size=20)
            freq_text = Text(str(node.freq), font="SimHei", color=BLACK, font_size=16)
            
            # 垂直排列字符和频率
            text_group = VGroup(char_text, freq_text).arrange(DOWN, buff=0.1)
            
            # 将文本放在圆圈中心
            text_group.move_to(circle.get_center())
            
            # 创建节点组
            node_group = VGroup(circle, text_group)
            
            # 水平排列节点
            node_group.shift(RIGHT * (i - 2.5) * 1.5)
            
            node_vgroups.append((node, node_group))
        
        # 同时创建所有节点
        self.play(LaggedStart(
            *[Create(vg[1]) for vg in node_vgroups],
            lag_ratio=0.1
        ))
        self.wait(1)
        
        # 解释每个节点都是独立的树
        explanation = Text("每个节点都是一棵独立的单节点树", 
                          font="SimHei", color=BLACK, font_size=24)
        explanation.next_to(title, DOWN, buff=0.5)
        self.play(Write(explanation))
        self.wait(2)
        
        # 清理屏幕，准备下一步
        self.play(
            FadeOut(title),
            FadeOut(explanation),
            *[FadeOut(vg[1]) for vg in node_vgroups]
        )
        
        # 保存节点和它们的可视化表示
        self.node_vgroups = node_vgroups
    
    def build_huffman_tree_animation(self, nodes):
        # 复制节点列表以便修改
        heap = nodes.copy()
        heapq.heapify(heap)
        
        # 标题
        title = Text("步骤2-3：循环合并节点构建霍夫曼树", 
                    font="SimHei", color=BLACK, font_size=32)
        title.to_edge(UP, buff=0.5)
        self.play(Write(title))
        
        # 创建初始堆的可视化
        heap_vgroups = []
        for i, node in enumerate(sorted(heap, key=lambda x: x.freq)):
            circle = Circle(radius=0.4, color=BLUE, fill_opacity=0.2)
            char_text = Text(node.char, font="SimHei", color=BLACK, font_size=20)
            freq_text = Text(str(node.freq), font="SimHei", color=BLACK, font_size=16)
            text_group = VGroup(char_text, freq_text).arrange(DOWN, buff=0.1)
            text_group.move_to(circle.get_center())
            node_group = VGroup(circle, text_group)
            node_group.shift(RIGHT * (i - 2.5) * 1.2)
            heap_vgroups.append((node, node_group))
        
        # 显示堆
        self.play(LaggedStart(
            *[Create(vg[1]) for vg in heap_vgroups],
            lag_ratio=0.1
        ))
        
        # 添加堆的标签
        heap_label = Text("优先队列（最小堆）", 
                         font="SimHei", color=BLACK, font_size=24)
        heap_label.next_to(heap_vgroups[0][1], UP, buff=0.5)
        self.play(Write(heap_label))
        self.wait(1)
        
        # 用于存储所有可视化的节点组
        all_node_groups = heap_vgroups.copy()
        tree_groups = []  # 存储树结构
        
        # 合并循环
        step = 1
        while len(heap) > 1:
            # 步骤说明
            step_text = Text(f"步骤 {step}: 合并频率最小的两个节点", 
                            font="SimHei", color=BLACK, font_size=24)
            step_text.next_to(title, DOWN, buff=0.5)
            self.play(Write(step_text))
            
            # 获取最小两个节点
            left_node = heapq.heappop(heap)
            right_node = heapq.heappop(heap)
            
            # 找到它们的可视化表示
            left_vg = None
            right_vg = None
            for vg in all_node_groups:
                if vg[0] == left_node:
                    left_vg = vg[1]
                if vg[0] == right_node:
                    right_vg = vg[1]
            
            # 高亮被选中的节点
            left_vg_copy = left_vg.copy()
            right_vg_copy = right_vg.copy()
            self.play(
                left_vg_copy.animate.set_color(RED),
                right_vg_copy.animate.set_color(RED)
            )
            
            # 移动到合并位置
            left_pos = left_vg_copy.get_center()
            right_pos = right_vg_copy.get_center()
            
            # 计算合并位置
            left_target = left_pos + UP * 2
            right_target = right_pos + UP * 2
            
            self.play(
                left_vg_copy.animate.move_to(left_target),
                right_vg_copy.animate.move_to(right_target)
            )
            self.wait(0.5)
            
            # 创建新节点（内部节点）
            merged_node = HuffmanNode(None, left_node.freq + right_node.freq)
            merged_node.left = left_node
            merged_node.right = right_node
            
            # 创建新节点的可视化（用绿色表示内部节点）
            merged_circle = Circle(radius=0.5, color=GREEN, fill_opacity=0.2)
            merged_freq_text = Text(str(merged_node.freq), 
                                   font="SimHei", color=BLACK, font_size=20)
            merged_freq_text.move_to(merged_circle.get_center())
            merged_group = VGroup(merged_circle, merged_freq_text)
            
            # 将新节点放在两个节点上方
            merged_group.move_to((left_target + right_target) / 2 + UP * 1.5)
            
            # 创建连接线
            left_line = Line(left_target, merged_group.get_bottom(), color=GREY)
            right_line = Line(right_target, merged_group.get_bottom(), color=GREY)
            
            # 在连接线上标注0和1
            left_label = Text("0", font="SimHei", color=BLACK, font_size=18)
            right_label = Text("1", font="SimHei", color=BLACK, font_size=18)
            
            left_label.next_to(left_line.get_center(), LEFT, buff=0.1)
            right_label.next_to(right_line.get_center(), RIGHT, buff=0.1)
            
            # 动画：显示新节点和连接线
            self.play(
                Create(left_line),
                Create(right_line)
            )
            self.play(
                Write(left_label),
                Write(right_label)
            )
            self.play(Create(merged_group))
            
            # 将新节点加入堆
            heapq.heappush(heap, merged_node)
            
            # 将新节点加入可视化列表
            all_node_groups.append((merged_node, merged_group))
            
            # 保存树结构用于后续动画
            tree_groups.append((merged_group, left_vg_copy, right_vg_copy, 
                               left_line, right_line, left_label, right_label))
            
            # 移除旧节点的可视化（从堆中）
            self.play(
                FadeOut(left_vg),
                FadeOut(right_vg),
                FadeOut(heap_label)
            )
            
            # 更新堆的可视化
            heap_vgroups = []
            for i, node in enumerate(sorted(heap, key=lambda x: x.freq)):
                # 找到节点的可视化
                for vg in all_node_groups:
                    if vg[0] == node:
                        node_group = vg[1]
                        break
                
                # 创建副本并移动到新位置
                node_copy = node_group.copy()
                node_copy.shift(DOWN * 3)  # 先移到底部
                node_copy.shift(RIGHT * (i - (len(heap)-1)/2) * 1.5)
                
                heap_vgroups.append((node, node_copy))
            
            # 动画：更新堆
            new_heap_animation = []
            for _, node_copy in heap_vgroups:
                new_heap_animation.append(FadeIn(node_copy))
            
            self.play(LaggedStart(*new_heap_animation, lag_ratio=0.1))
            
            # 更新堆标签
            heap_label = Text("优先队列（最小堆）", 
                             font="SimHei", color=BLACK, font_size=24)
            heap_label.next_to(heap_vgroups[0][1], UP, buff=0.5)
            self.play(Write(heap_label))
            
            self.wait(1)
            
            # 清理步骤文本
            self.play(FadeOut(step_text))
            
            step += 1
        
        # 步骤4：展示完整的霍夫曼树
        self.play(FadeOut(heap_label))
        
        # 将堆中的最后一个节点（根节点）高亮显示
        root_node = heap[0]
        root_vg = None
        for vg in all_node_groups:
            if vg[0] == root_node:
                root_vg = vg[1]
                break
        
        # 将所有树元素移动到合适位置展示完整树
        tree_title = Text("步骤4：霍夫曼树构建完成！", 
                         font="SimHei", color=GREEN, font_size=32)
        tree_title.to_edge(UP, buff=0.5)
        
        self.play(
            Transform(title, tree_title),
            LaggedStart(
                *[vg[1].animate.move_to(ORIGIN + UP * 0.5).scale(0.8) 
                  for vg in all_node_groups],
                lag_ratio=0.1
            )
        )
        
        # 庆祝动画：让整棵树闪烁
        self.play(
            Flash(root_vg, color=YELLOW, line_length=0.3, num_lines=12),
            run_time=2
        )
        self.wait(2)
        
        # 保存霍夫曼树的根节点用于下一个场景
        self.huffman_root = root_node
        self.all_tree_elements = tree_groups

class Scene3_GenerateCodesAndCompare(Scene):
    def construct(self):
        self.camera.background_color = WHITE
        
        # 从前一个场景获取霍夫曼树的根节点
        # 在实际运行中，这些值应该从前一个场景传递过来
        # 这里我们重新构建树以演示
        
        # 重新构建霍夫曼树
        heap = [HuffmanNode(char, freq) for char, freq in freq_map.items()]
        heapq.heapify(heap)
        
        while len(heap) > 1:
            left = heapq.heappop(heap)
            right = heapq.heappop(heap)
            merged = HuffmanNode(None, left.freq + right.freq)
            merged.left = left
            merged.right = right
            heapq.heappush(heap, merged)
        
        root = heap[0]
        
        # 标题
        title = Text("生成霍夫曼编码表", 
                    font="SimHei", color=BLACK, font_size=32)
        title.to_edge(UP, buff=0.5)
        self.play(Write(title))
        
        # 构建编码表
        code_dict = self.get_codes(root)
        
        # 显示编码表
        table_title = Text("霍夫曼编码表:", 
                          font="SimHei", color=BLACK, font_size=28)
        table_title.next_to(title, DOWN, buff=1)
        self.play(Write(table_title))
        
        # 创建编码表
        table = VGroup()
        for i, (char, code) in enumerate(code_dict.items()):
            char_text = Text(char, font="SimHei", color=BLACK, font_size=24)
            freq_text = Text(str(freq_map[char]), font="SimHei", color=BLACK, font_size=24)
            code_text = Text(code, font="SimHei", color=BLUE_D, font_size=24)
            
            row = VGroup(char_text, freq_text, code_text).arrange(RIGHT, buff=1)
            row.shift(DOWN * i * 0.7)
            table.add(row)
        
        table.next_to(table_title, DOWN, buff=0.7)
        
        # 添加表头
        header = VGroup(
            Text("字符", font="SimHei", color=BLACK, font_size=24),
            Text("频率", font="SimHei", color=BLACK, font_size=24),
            Text("霍夫曼编码", font="SimHei", color=BLACK, font_size=24)
        ).arrange(RIGHT, buff=1)
        header.next_to(table, UP, buff=0.5)
        
        self.play(Create(header))
        self.play(LaggedStart(*[Create(row) for row in table], lag_ratio=0.2))
        self.wait(2)
        
        # 计算霍夫曼编码的总长度
        huffman_total_bits = 0
        for char, code in code_dict.items():
            huffman_total_bits += freq_map[char] * len(code)
        
        # 固定长度编码的总长度（从Scene1获取）
        fixed_total_bits = 100  # 这是从Scene1计算的值
        
        # 对比展示
        comparison_title = Text("编码长度对比:", 
                               font="SimHei", color=BLACK, font_size=28)
        comparison_title.next_to(table, DOWN, buff=1.5)
        
        fixed_text = Text(f"固定长度编码总长度: {fixed_total_bits} 比特", 
                         font="SimHei", color=BLACK, font_size=24)
        huffman_text = Text(f"霍夫曼编码总长度: {huffman_total_bits} 比特", 
                           font="SimHei", color=GREEN, font_size=24)
        
        fixed_text.next_to(comparison_title, DOWN, buff=0.5, aligned_edge=LEFT)
        huffman_text.next_to(fixed_text, DOWN, buff=0.3, aligned_edge=LEFT)
        
        self.play(Write(comparison_title))
        self.play(Write(fixed_text))
        self.play(Write(huffman_text))
        
        # 计算压缩率
        compression_rate = (1 - huffman_total_bits / fixed_total_bits) * 100
        compression_text = Text(f"压缩率: {compression_rate:.1f}%", 
                               font="SimHei", color=RED, font_size=28)
        compression_text.next_to(huffman_text, DOWN, buff=0.8)
        
        self.play(Write(compression_text))
        self.wait(2)
        
        # 演示前缀码特性
        prefix_demo_title = Text("前缀码特性验证:", 
                                font="SimHei", color=BLACK, font_size=28)
        prefix_demo_title.to_edge(DOWN, buff=1)
        
        example1 = Text("F的编码: 0", font="SimHei", color=BLACK, font_size=24)
        example2 = Text("C的编码: 100", font="SimHei", color=BLACK, font_size=24)
        prefix_text = Text("100不是0的前缀，0也不是100的前缀 ✓", 
                          font="SimHei", color=GREEN, font_size=24)
        
        example1.next_to(prefix_demo_title, UP, buff=0.5, aligned_edge=LEFT)
        example2.next_to(example1, DOWN, buff=0.3, aligned_edge=LEFT)
        prefix_text.next_to(example2, DOWN, buff=0.5, aligned_edge=LEFT)
        
        self.play(FadeIn(prefix_demo_title))
        self.play(Write(example1))
        self.play(Write(example2))
        self.play(Write(prefix_text))
        self.wait(2)
        
        # 清理屏幕，准备下一个场景
        self.play(
            FadeOut(title),
            FadeOut(table_title),
            FadeOut(header),
            FadeOut(table),
            FadeOut(comparison_title),
            FadeOut(fixed_text),
            FadeOut(huffman_text),
            FadeOut(compression_text),
            FadeOut(prefix_demo_title),
            FadeOut(example1),
            FadeOut(example2),
            FadeOut(prefix_text)
        )
    
    def get_codes(self, root, prefix="", code_dict={}):
        """递归获取霍夫曼编码"""
        if root is not None:
            if root.char is not None:  # 叶子节点
                code_dict[root.char] = prefix
                root.code = prefix
            self.get_codes(root.left, prefix + "0", code_dict)
            self.get_codes(root.right, prefix + "1", code_dict)
        return code_dict

class Scene4_Summary(Scene):
    def construct(self):
        self.camera.background_color = WHITE
        
        # 标题
        title = Text("霍夫曼编码算法总结", 
                    font="SimHei", color=BLACK, font_size=42)
        title.to_edge(UP, buff=0.5)
        self.play(Write(title))
        
        # 算法步骤总结
        steps_title = Text("算法步骤:", 
                          font="SimHei", color=BLUE_D, font_size=32)
        steps_title.next_to(title, DOWN, buff=1, aligned_edge=LEFT)
        
        steps = [
            "1. 初始化：将每个字符作为独立的单节点树",
            "2. 构建优先队列：按频率从小到大排列节点",
            "3. 循环合并：重复取出频率最小的两个节点，合并为新节点",
            "4. 生成编码：从根节点到叶子节点的路径即为编码"
        ]
        
        steps_group = VGroup()
        for i, step in enumerate(steps):
            step_text = Text(step, font="SimHei", color=BLACK, font_size=24)
            step_text.next_to(steps_title, DOWN, buff=0.5 + i * 0.6, aligned_edge=LEFT)
            steps_group.add(step_text)
        
        self.play(Write(steps_title))
        self.play(LaggedStart(*[Write(step) for step in steps_group], lag_ratio=0.3))
        self.wait(2)
        
        # 复杂度分析
        complexity_title = Text("复杂度分析:", 
                               font="SimHei", color=BLUE_D, font_size=32)
        complexity_title.next_to(steps_group, DOWN, buff=1.5, aligned_edge=LEFT)
        
        time_complexity = Text("时间复杂度: O(n log n)", 
                              font="SimHei", color=BLACK, font_size=28)
        space_complexity = Text("空间复杂度: O(n)", 
                               font="SimHei", color=BLACK, font_size=28)
        
        time_complexity.next_to(complexity_title, DOWN, buff=0.5, aligned_edge=LEFT)
        space_complexity.next_to(time_complexity, DOWN, buff=0.3, aligned_edge=LEFT)
        
        self.play(Write(complexity_title))
        self.play(Write(time_complexity))
        self.play(Write(space_complexity))
        
        # 算法特性
        properties_title = Text("算法特性:", 
                               font="SimHei", color=BLUE_D, font_size=32)
        properties_title.next_to(space_complexity, DOWN, buff=1, aligned_edge=LEFT)
        
        properties = [
            "• 贪心选择性质：每次选择频率最小的两个节点",
            "• 最优子结构：问题的最优解包含子问题的最优解",
            "• 产生最优前缀码：证明使用贪心算法得到的是最优解"
        ]
        
        properties_group = VGroup()
        for i, prop in enumerate(properties):
            prop_text = Text(prop, font="SimHei", color=BLACK, font_size=24)
            prop_text.next_to(properties_title, DOWN, buff=0.5 + i * 0.6, aligned_edge=LEFT)
            properties_group.add(prop_text)
        
        self.play(Write(properties_title))
        self.play(LaggedStart(*[Write(prop) for prop in properties_group], lag_ratio=0.3))
        
        # 实际应用
        applications_title = Text("实际应用:", 
                                 font="SimHei", color=BLUE_D, font_size=32)
        applications_title.next_to(properties_group, DOWN, buff=1, aligned_edge=LEFT)
        
        applications = [
            "• ZIP压缩文件格式",
            "• JPEG图像压缩",
            "• MP3音频压缩",
            "• 多种文件格式中的熵编码"
        ]
        
        apps_group = VGroup()
        for i, app in enumerate(applications):
            app_text = Text(app, font="SimHei", color=BLACK, font_size=24)
            app_text.next_to(applications_title, DOWN, buff=0.5 + i * 0.6, aligned_edge=LEFT)
            apps_group.add(app_text)
        
        self.play(Write(applications_title))
        self.play(LaggedStart(*[Write(app) for app in apps_group], lag_ratio=0.3))
        self.wait(2)
        
        # 结束语
        end_title = Text("谢谢观看！", 
                        font="SimHei", color=GREEN, font_size=48)
        end_subtitle = Text("霍夫曼编码 - 数据压缩的经典算法", 
                           font="SimHei", color=BLUE_D, font_size=32)
        
        end_title.move_to(ORIGIN)
        end_subtitle.next_to(end_title, DOWN, buff=0.5)
        
        # 淡出所有内容，显示结束语
        self.play(
            FadeOut(title),
            FadeOut(steps_title),
            FadeOut(steps_group),
            FadeOut(complexity_title),
            FadeOut(time_complexity),
            FadeOut(space_complexity),
            FadeOut(properties_title),
            FadeOut(properties_group),
            FadeOut(applications_title),
            FadeOut(apps_group)
        )
        
        self.play(Write(end_title))
        self.play(Write(end_subtitle))
        self.wait(3)

# 主函数，用于按顺序运行所有场景
def main():
    # 创建场景序列
    scenes = [
        Scene1_TitleAndProblem,
        Scene2_BuildHuffmanTree,
        Scene3_GenerateCodesAndCompare,
        Scene4_Summary
    ]
    
    # 运行所有场景
    for scene in scenes:
        scene().render()

if __name__ == "__main__":
    main()
