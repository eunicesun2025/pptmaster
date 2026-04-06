"""
Streamlit app for PPTMaster - AI-powered PPT generation tool.
"""

import streamlit as st
import os
from io import BytesIO
from typing import Optional
from llm import QwenClient, load_prompt_template
from ppt_generator import PPTGenerator


# Page config
st.set_page_config(
    page_title="PPTMaster",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


def save_prompt_template(content: str) -> bool:
    """Save prompt template to file."""
    try:
        with open("prompt.txt", "w", encoding="utf-8") as f:
            f.write(content)
        return True
    except Exception as e:
        st.error(f"保存失败: {str(e)}")
        return False

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    </style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "ppt_content" not in st.session_state:
        st.session_state.ppt_content = None
    if "ppt_file" not in st.session_state:
        st.session_state.ppt_file = None
    if "error" not in st.session_state:
        st.session_state.error = None


def check_qwen_api_key() -> bool:
    """Check if Qwen API key is configured."""
    api_key = os.getenv("QWEN_API_KEY")
    if not api_key:
        st.error("""
        ⚠️ Qwen API key not found!

        Please set your Qwen API key as an environment variable:

        ```bash
        export QWEN_API_KEY="your-api-key-here"
        ```

        Then restart the app.
        """)
        return False
    return True


def generate_ppt(
    audience: str,
    stage: str,
    expected_action: str,
    raw_content: str
) -> tuple[bool, str, Optional[BytesIO]]:
    """
    Generate PPT content and file.

    Returns:
        Tuple of (success, markdown_content, ppt_file)
    """
    try:
        # Load prompt template
        with st.spinner("Loading prompt template..."):
            prompt_template = load_prompt_template()

        # Initialize Qwen client
        with st.spinner("Connecting to Qwen API..."):
            client = QwenClient()

        # Generate structured content
        with st.spinner("Generating PPT structure with AI (this may take 30-60 seconds)..."):
            markdown_content = client.generate_ppt_content(
                audience=audience,
                stage=stage,
                expected_action=expected_action,
                raw_content=raw_content,
                prompt_template=prompt_template
            )

        # Generate PPT file
        with st.spinner("Creating PowerPoint file..."):
            generator = PPTGenerator()
            generator.create_presentation(markdown_content)

            # Save to BytesIO for download
            ppt_buffer = BytesIO()
            generator.prs.save(ppt_buffer)
            ppt_buffer.seek(0)

        return True, markdown_content, ppt_buffer

    except Exception as e:
        return False, str(e), None


def main():
    """Main app function."""
    init_session_state()

    # Check API key first
    if not check_qwen_api_key():
        st.stop()

    # Sidebar - Prompt Management
    with st.sidebar:
        st.header("⚙️ 设置")

        page = st.radio(
            "选择页面",
            ["📊 生成 PPT", "📝 系统提示词"],
            label_visibility="collapsed"
        )

        st.markdown("---")
        st.info('💡 在"系统提示词"页面可以随时修改 AI 的输出规则和格式')

    # System Prompt Management Page
    if page == "📝 系统提示词":
        st.markdown('<div class="main-header">📝 系统提示词管理</div>', unsafe_allow_html=True)

        st.markdown("""
        在这里编辑系统提示词，修改后点击保存按钮即可生效。

        **提示**: 提示词中的变量占位符：
        - `{audience}` - 受众对象
        - `{stage}` - 汇报阶段
        - `{expected_action}` - 期望行动
        - `{raw_content}` - 原始内容
        """)

        # Load current prompt
        if "current_prompt" not in st.session_state:
            try:
                with open("prompt.txt", "r", encoding="utf-8") as f:
                    st.session_state.current_prompt = f.read()
            except:
                st.session_state.current_prompt = ""

        # Text editor
        edited_prompt = st.text_area(
            "系统提示词",
            value=st.session_state.current_prompt,
            height=500,
            help="编辑系统提示词模板",
            key="prompt_editor"
        )

        # Save and Reset buttons
        col1, col2 = st.columns(2)

        with col1:
            if st.button("💾 保存修改", use_container_width=True, type="primary"):
                if save_prompt_template(edited_prompt):
                    st.session_state.current_prompt = edited_prompt
                    st.success("✅ 提示词已保存！")
                    st.balloons()

        with col2:
            if st.button("🔄 重置为原始内容", use_container_width=True):
                try:
                    with open("prompt.txt", "r", encoding="utf-8") as f:
                        st.session_state.current_prompt = f.read()
                    st.rerun()
                except:
                    st.error("无法重置")

        # Preview section
        st.markdown("---")
        st.subheader("👀 预览变量替换后的提示词")

        preview_audience = st.text_input("示例 - Audience", value="Executive Team")
        preview_stage = st.text_input("示例 - Stage", value="Progress Update")
        preview_action = st.text_input("示例 - Expected Action", value="Approval")
        preview_content = st.text_area("示例 - Raw Content", value="项目进展摘要...", height=100)

        if st.button("🔍 预览", use_container_width=True):
            try:
                preview_prompt = edited_prompt.format(
                    audience=preview_audience,
                    stage=preview_stage,
                    expected_action=preview_action,
                    raw_content=preview_content
                )
                with st.expander("查看完整提示词", expanded=True):
                    st.markdown("```markdown\n" + preview_prompt + "\n```")
            except Exception as e:
                st.error(f"预览失败: {str(e)}")

        return  # End of prompt management page

    # Main PPT Generation Page
    st.markdown('<div class="main-header">📊 PPTMaster</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #666; margin-bottom: 2rem;">
    Generate structured, business-ready PowerPoint presentations using AI
    </div>
""", unsafe_allow_html=True)

    # Input form
    with st.form("ppt_form"):
        st.subheader("📝 Input Information")

        col1, col2 = st.columns(2)

        with col1:
            audience = st.text_input(
                "Audience *",
                placeholder="e.g., Executive Team, Technical Leads, Clients",
                help="Who will be viewing this presentation?"
            )

            stage = st.text_input(
                "Stage *",
                placeholder="e.g., Proposal, Progress Update, Final Review",
                help="What stage is this presentation at?"
            )

        with col2:
            expected_action = st.text_input(
                "Expected Action *",
                placeholder="e.g., Approval, Feedback, Funding Decision",
                help="What do you want the audience to do after seeing this?"
            )

        raw_content = st.text_area(
            "Raw Content *",
            placeholder="Paste your raw material here... project notes, technical documentation, meeting notes, etc.",
            height=200,
            help="The raw information you want to transform into a structured presentation"
        )

        # Form submission
        submitted = st.form_submit_button(
            "🚀 Generate PPT",
            use_container_width=True,
            type="primary"
        )

    # Handle form submission
    if submitted:
        # Validate inputs
        if not all([audience, stage, expected_action, raw_content]):
            st.error("⚠️ Please fill in all required fields.")
            st.stop()

        # Clear previous results
        st.session_state.ppt_content = None
        st.session_state.ppt_file = None
        st.session_state.error = None

        # Generate PPT
        success, result, ppt_file = generate_ppt(
            audience=audience,
            stage=stage,
            expected_action=expected_action,
            raw_content=raw_content
        )

        if success:
            st.session_state.ppt_content = result
            st.session_state.ppt_file = ppt_file
        else:
            st.session_state.error = result

    # Display results
    if st.session_state.error:
        st.error(f"❌ Error: {st.session_state.error}")

    if st.session_state.ppt_content:
        st.success("✅ PPT generated successfully!")

        # Show markdown content
        st.subheader("📄 Generated Content")
        with st.expander("View Generated Markdown", expanded=True):
            st.markdown(st.session_state.ppt_content)

        # Download button
        if st.session_state.ppt_file:
            st.subheader("💾 Download")
            st.download_button(
                label="📥 Download PowerPoint File",
                data=st.session_state.ppt_file,
                file_name="generated_presentation.pptx",
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=True
            )

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #999; font-size: 0.9rem;">
    💡 Tip: Review the generated content before downloading. You can regenerate with modified input if needed.
    </div>
""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
