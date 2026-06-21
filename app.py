import gradio as gr
from sidekick import Sidekick

async def setup():
    sidekick = Sidekick()
    await sidekick.setup()
    return sidekick

async def process_message(sidekick, message, success_criteria, history):
    if not sidekick:
        gr.Warning("Backend initialization failed. Check your .env file!")
        return history, sidekick

    # 💡 REMOVED the strict block so success_criteria can now be optional/empty!
    updated_history = await sidekick.run_superstep(message, success_criteria, history)
    return updated_history, sidekick

async def reset():
    new_sidekick = Sidekick()
    await new_sidekick.setup()
    return "", "", None, new_sidekick

def free_resources(sidekick):
    if sidekick:
        sidekick.cleanup()

# --- DESIGN GRAPHICAL INTERFACE (Gradio 6 Compatible Syntax Layout) ---
with gr.Blocks(title="Sidekick OS") as ui:
    gr.Markdown("## ⚡ Sidekick Personal Co-Worker (Autonomous Agent Loop)")
    
    # State container to persist our engine across browser tabs safely
    sidekick_state = gr.State(delete_callback=free_resources)

    with gr.Row():
        chatbot = gr.Chatbot(label="Agent Workspace Log", height=350) # Type parameter omitted for Gradio 6 compatibility
        
    with gr.Group():
        with gr.Row():
            message = gr.Textbox(show_label=False, placeholder="What assignment do you want your sidekick to complete?")
        with gr.Row():
            success_criteria = gr.Textbox(show_label=False, placeholder="What are the strict quality metrics/success criteria for this assignment?")
            
    with gr.Row():
        reset_button = gr.Button("Reset Session", variant="stop")
        go_button = gr.Button("Execute Superstep!", variant="primary")

    # App lifecycle binding hooks
    ui.load(setup, [], [sidekick_state])
    
    inputs = [sidekick_state, message, success_criteria, chatbot]
    outputs = [chatbot, sidekick_state]
    
    message.submit(process_message, inputs, outputs)
    success_criteria.submit(process_message, inputs, outputs)
    go_button.click(process_message, inputs, outputs)
    reset_button.click(reset, [], [message, success_criteria, chatbot, sidekick_state])

if __name__ == "__main__":
    # Gradio 6 theme parameter mapping
    ui.launch(inbrowser=True, theme=gr.themes.Default(primary_hue="emerald"))