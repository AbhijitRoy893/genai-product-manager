"""
Entry point: a Gradio UI on top of ProductService + AIAssistant.

Run with:  python -m app.main
"""

import logging
from typing import Optional

import gradio as gr
from pydantic import ValidationError

from app.ai_assistant import AIAssistant
from app.config import settings
from app.services import DuplicateProductError, ProductError, ProductNotFoundError, ProductService, format_validation_error

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

service = ProductService()

try:
    assistant: Optional[AIAssistant] = AIAssistant()
except EnvironmentError as exc:
    logging.getLogger(__name__).warning(str(exc))
    assistant = None


def render_products() -> str:
    products = service.list_products()
    if not products:
        return "No products available. Click 'Load Sample Data' or add one below."
    lines = []
    for p in products:
        lines.append(f"ID {p.product_id:<4} | {p.name:<28} | ₹{p.price:,.2f}")
    return "\n".join(lines)


def ui_load_sample():
    msg = service.load_sample_data()
    return msg, render_products()


def ui_view():
    return render_products()


def ui_add(pid, name, price):
    try:
        service.add_product(int(pid), name, float(price))
        return "✅ Product added.", render_products()
    except (ValueError, TypeError):
        return "❌ Product ID and price must be numeric.", render_products()
    except ValidationError as exc:
        return f"❌ {format_validation_error(exc)}", render_products()
    except DuplicateProductError as exc:
        return f"❌ {exc}", render_products()


def ui_search(pid):
    try:
        p = service.get_product(int(pid))
        return f"Found → ID {p.product_id} | {p.name} | ₹{p.price:,.2f}"
    except (ValueError, TypeError):
        return "❌ Product ID must be numeric."
    except ProductNotFoundError as exc:
        return f"❌ {exc}"


def ui_update(pid, name, price):
    try:
        service.update_product(int(pid), name, float(price))
        return "✅ Product updated.", render_products()
    except (ValueError, TypeError):
        return "❌ Product ID and price must be numeric.", render_products()
    except ValidationError as exc:
        return f"❌ {format_validation_error(exc)}", render_products()
    except ProductNotFoundError as exc:
        return f"❌ {exc}", render_products()


def ui_delete(pid):
    try:
        service.delete_product(int(pid))
        return "✅ Product deleted.", render_products()
    except (ValueError, TypeError):
        return "❌ Product ID must be numeric.", render_products()
    except ProductNotFoundError as exc:
        return f"❌ {exc}", render_products()


def ui_ask(query):
    if assistant is None:
        return "⚠️ AI assistant unavailable: GROQ_API_KEY is not configured (see .env.example)."
    return assistant.ask(query, service.list_products())


with gr.Blocks(title="GenAI Product Manager") as app:
    gr.Markdown("# 🛒 Product Management System — with GenAI Assistant")
    gr.Markdown(
        "A CRUD product catalog backed by SQLite, with a Groq-powered LLM "
        "assistant that answers questions grounded in the live catalog."
    )

    status_box = gr.Textbox(label="Status", interactive=False)
    catalog_box = gr.Textbox(label="Catalog", lines=14, interactive=False)

    with gr.Row():
        load_btn = gr.Button("Load Sample Data")
        view_btn = gr.Button("Refresh Catalog")

    load_btn.click(ui_load_sample, outputs=[status_box, catalog_box])
    view_btn.click(ui_view, outputs=catalog_box)

    with gr.Tab("Add"):
        a_id = gr.Number(label="Product ID", precision=0)
        a_name = gr.Textbox(label="Name")
        a_price = gr.Number(label="Price")
        a_btn = gr.Button("Add Product")
        a_btn.click(ui_add, inputs=[a_id, a_name, a_price], outputs=[status_box, catalog_box])

    with gr.Tab("Search"):
        s_id = gr.Number(label="Product ID", precision=0)
        s_out = gr.Textbox(label="Result", interactive=False)
        s_btn = gr.Button("Search")
        s_btn.click(ui_search, inputs=s_id, outputs=s_out)

    with gr.Tab("Update"):
        u_id = gr.Number(label="Product ID", precision=0)
        u_name = gr.Textbox(label="New Name")
        u_price = gr.Number(label="New Price")
        u_btn = gr.Button("Update Product")
        u_btn.click(ui_update, inputs=[u_id, u_name, u_price], outputs=[status_box, catalog_box])

    with gr.Tab("Delete"):
        d_id = gr.Number(label="Product ID", precision=0)
        d_btn = gr.Button("Delete Product")
        d_btn.click(ui_delete, inputs=d_id, outputs=[status_box, catalog_box])

    with gr.Tab("Ask AI 🤖"):
        q_in = gr.Textbox(label="Ask anything about the catalog", lines=3)
        q_out = gr.Textbox(label="AI Response", lines=8, interactive=False)
        q_btn = gr.Button("Ask")
        q_btn.click(ui_ask, inputs=q_in, outputs=q_out)


if __name__ == "__main__":
    app.launch()
