from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.database import Repository
from bot.keyboards import list_kb
from bot.services import format_local
from bot.services.i18n import Translator

router = Router(name="list_reminders")

PAGE_SIZE = 5


async def _render(message: Message, repo: Repository, t: Translator, *, page: int = 1) -> None:
    offset = (page - 1) * PAGE_SIZE
    items, total = await repo.list_reminders(active_only=True, offset=offset, limit=PAGE_SIZE)
    pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    if total == 0:
        await message.edit_text(
            t("list-empty"),
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text=t("menu-new"), callback_data="m:new")],
                    [InlineKeyboardButton(text=t("back"), callback_data="m:main")],
                ]
            ),
            parse_mode=ParseMode.HTML,
        )
        return

    tz_format = [format_local(r.fire_at, repo.user.timezone) for r in items]
    header = t("list-header", total=total)
    page_line = t("list-page", page=page, pages=pages)
    await message.edit_text(
        f"{header}\n<i>{page_line}</i>",
        reply_markup=list_kb(t, items, tz_format, page=page, pages=pages),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "m:list")
async def open_list(cq: CallbackQuery, repo: Repository, t: Translator) -> None:
    if isinstance(cq.message, Message):
        await _render(cq.message, repo, t, page=1)
    await cq.answer()


@router.callback_query(F.data.startswith("lp:") & ~F.data.endswith("noop"))
async def turn_page(cq: CallbackQuery, repo: Repository, t: Translator) -> None:
    page = int((cq.data or "").split(":")[-1])
    if isinstance(cq.message, Message):
        await _render(cq.message, repo, t, page=page)
    await cq.answer()


@router.callback_query(F.data == "lp:noop")
async def noop(cq: CallbackQuery) -> None:
    await cq.answer()
