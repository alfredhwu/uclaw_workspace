#!/usr/bin/env python3
import os
import subprocess
import sys
import tempfile
import shutil

# First ensure pip is available
def ensure_pip():
    try:
        import pip
        print("Pip already available")
        return True
    except ImportError:
        print("Installing pip via ensurepip...")
        try:
            subprocess.run([sys.executable, '-m', 'ensurepip', '--user', '--upgrade'], 
                          check=True, capture_output=True)
            # Add user site-packages to path
            import site
            site.addsitedir(site.USER_SITE)
            import pip
            print("Pip installed successfully")
            return True
        except Exception as e:
            print(f"Failed to install pip: {e}")
            return False

def install_fpdf():
    try:
        import fpdf
        print("FPDF already installed")
        return True
    except ImportError:
        print("Installing fpdf via pip...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '--user', 'fpdf'], 
                          check=True, capture_output=True)
            import fpdf
            print("FPDF installed successfully")
            return True
        except Exception as e:
            print(f"Failed to install fpdf: {e}")
            return False

def create_pdf(content, output_path):
    from fpdf import FPDF
    
    pdf = FPDF()
    pdf.add_page()
    pdf.add_font('DejaVu', '', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', uni=True)
    pdf.set_font('DejaVu', '', 12)
    
    # Title
    pdf.set_font('DejaVu', 'B', 16)
    pdf.cell(0, 10, '中国科技媒体本周十大AI产品新闻（3月4日–10日）', ln=True, align='C')
    pdf.ln(10)
    
    # Content
    pdf.set_font('DejaVu', '', 12)
    lines = content.split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            pdf.ln(5)
            continue
        if line.startswith(tuple(str(i) for i in range(1, 11))):
            pdf.set_font('DejaVu', 'B', 12)
            pdf.cell(0, 8, line, ln=True)
            pdf.set_font('DejaVu', '', 12)
        elif line.startswith('来源：'):
            pdf.set_font('DejaVu', 'I', 11)
            pdf.cell(0, 6, line, ln=True)
            pdf.set_font('DejaVu', '', 12)
        elif line.startswith('链接：'):
            pdf.set_font('DejaVu', '', 10)
            pdf.cell(0, 6, line, ln=True)
            pdf.set_font('DejaVu', '', 12)
        elif line.startswith('摘要：'):
            pdf.set_font('DejaVu', '', 11)
            pdf.multi_cell(0, 6, line)
            pdf.ln(2)
            pdf.set_font('DejaVu', '', 12)
        else:
            pdf.multi_cell(0, 6, line)
    
    pdf.output(output_path)
    print(f"PDF saved to {output_path}")

def main():
    content = """中国科技媒体本周十大AI产品新闻（3月4日–10日）

1. AI“小龙虾”消费热潮
来源：虎嗅
链接：http://www.huxiu.com/article/4840479.html?f=wangzhan
摘要：一款被戏称为“小龙虾”的AI智能硬件在社交媒体上爆火，引发全国抢购。文章探讨该产品是真正实用，还是又一场过度营销的消费狂欢。

2. 腾讯发布 WorkBuddy——类 OpenClaw 的职场AI助手
来源：TechNode
链接：https://technode.com/2026/03/09/tencent-launches-openclaw-like-workplace-ai-agent-workbuddy/
摘要：腾讯推出 WorkBuddy，一款明确借鉴 OpenClaw 架构的企业级AI助手，旨在自动化日常办公任务，标志着腾讯正式进入蓬勃发展的AI智能体市场。

3. OpenClaw 在中国引发AI智能体热潮
来源：TechNode
链接：https://technode.com/2026/03/10/openclaw-sparks-boom-as-chinese-firms-race-into-the-ai-agent-era/
摘要：OpenClaw 的成功促使一批中国科技公司纷纷推出自己的AI智能体产品，围绕职场与个人AI助手形成了一个小型产业。

4. AI生成短剧《霍去病》被证伪
来源：虎嗅
链接：http://www.huxiu.com/article/4840071.html?f=wangzhan
摘要：行业内部人士否认存在一部名为“霍去病”的AI生成历史短剧，澄清从未有过3000元制作80集的项目。反映了AI生成视频内容在炒作与现实之间的差距。

5. AI招牌渗透县城市场
来源：钛媒体
链接：https://www.tmtpost.com/7906982.html
摘要：AI驱动的数字招牌和智能展示系统正从大城市向县级城市扩散，展示了AI基础设施如何在日常商业中变得无处不在。

6. 31岁AI创业者成90后女首富
来源：钛媒体
链接：https://www.tmtpost.com/7906900.html
摘要：一位31岁的中国女性通过AI创业 reportedly 积累 900亿元人民币 财富，成为90后女性首富。该故事凸显了中国AI初创公司的造富潜力。

7. 华为发布896线激光雷达，助力自动驾驶
来源：虎嗅
链接：http://www.huxiu.com/article/4839768.html?f=wangzhan
摘要：华为推出新一代双光路图像级激光雷达，896线——号称是目前量产车规级激光雷达中线数最高的产品。该硬件是华为鸿蒙智行实现L4/L5自动驾驶的关键使能器。

8. 小鹏第二代VLA模型——“直觉式”自动驾驶
来源：虎嗅
链接：http://www.huxiu.com/article/4839667.html?f=wangzhan
摘要：小鹏展示其第二代视觉-语言-动作（VLA）模型，去除了中间的“语言翻译”环节，实现“直觉反应”而非“思考再行动”。标志小鹏正从汽车制造商向AI驱动的出行公司转型。

9. AI芯片/处理器竞争白热化
来源：钛媒体
链接：https://www.tmtpost.com/7907496.html
摘要：报道AI芯片领域竞争加剧，国内厂商正加速研发英伟达的替代品。可能涉及寒武纪、地平线、华为昇腾等公司的最新动态。

10. 宜宾设立200亿元AI产业基金
来源：36氪
链接：https://36kr.com/p/3717075892778368?f=rss
摘要：四川宜宾市推出 200亿元人民币 的AI产业基金，目标投向长三角地区。基金将聚焦具身智能、垂直AI应用和数据基础设施——旨在将实验室算法转化为商业化产品。

方法论：扫描36氪、虎嗅、钛媒体、TechNode的RSS源（近7天）；筛选出具有明确产品发布信号的AI相关报道；按相关性和时效性排序。
扫描总数：2,057条 → 31条AI相关 → 10条产品重点报道。"""
    
    # Ensure pip and fpdf
    if not ensure_pip():
        print("Cannot proceed without pip")
        return
    if not install_fpdf():
        print("Cannot proceed without fpdf")
        return
    
    # Create PDF
    output_path = os.path.join(os.getcwd(), "AI_Product_News_Summary.pdf")
    create_pdf(content, output_path)
    
    print(f"\nPDF generated successfully: {output_path}")
    print(f"File size: {os.path.getsize(output_path)} bytes")

if __name__ == '__main__':
    main()