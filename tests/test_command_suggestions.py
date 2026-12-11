"""Tests for Telegram slash-command suggestion registration."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from telegram import BotCommandScopeChat, BotCommandScopeDefault
from telegram.error import TelegramError

import bot


def test_publishes_public_and_multiple_moderator_commands(monkeypatch):
    monkeypatch.setattr(bot, "MODERATOR_IDS", {456, 123})
    set_commands = AsyncMock()
    application = SimpleNamespace(bot=SimpleNamespace(set_my_commands=set_commands))

    asyncio.run(bot.publish_bot_commands(application))

    assert set_commands.await_count == 3
    public_call, first_mod_call, second_mod_call = set_commands.await_args_list

    public = public_call.args[0]
    assert isinstance(public_call.kwargs["scope"], BotCommandScopeDefault)
    assert [command.command for command in public] == [
        "start", "help", "found", "lost", "cancel", "myreports", "search"
    ]
    assert all(command.description for command in public)

    for call, moderator_id in [(first_mod_call, 123), (second_mod_call, 456)]:
        assert isinstance(call.kwargs["scope"], BotCommandScopeChat)
        assert call.kwargs["scope"].chat_id == moderator_id
        assert [command.command for command in call.args[0]] == [
            "start", "help", "found", "lost", "cancel", "myreports", "search",
            "pending", "remove", "claims",
        ]


def test_empty_moderator_list_publishes_only_default(monkeypatch):
    monkeypatch.setattr(bot, "MODERATOR_IDS", set())
    set_commands = AsyncMock()
    application = SimpleNamespace(bot=SimpleNamespace(set_my_commands=set_commands))

    asyncio.run(bot.publish_bot_commands(application))

    set_commands.assert_awaited_once()
    assert isinstance(set_commands.await_args.kwargs["scope"], BotCommandScopeDefault)


def test_moderator_failure_does_not_skip_next_moderator(monkeypatch, caplog):
    monkeypatch.setattr(bot, "MODERATOR_IDS", {123, 456})
    set_commands = AsyncMock(
        side_effect=[None, TelegramError("moderator unavailable"), None]
    )
    application = SimpleNamespace(bot=SimpleNamespace(set_my_commands=set_commands))

    asyncio.run(bot.publish_bot_commands(application))

    assert set_commands.await_count == 3
    assert "Could not publish commands for moderator 123" in caplog.text
    assert set_commands.await_args.kwargs["scope"].chat_id == 456


def test_default_registration_failure_is_not_hidden(monkeypatch):
    monkeypatch.setattr(bot, "MODERATOR_IDS", {123})
    set_commands = AsyncMock(side_effect=TelegramError("default unavailable"))
    application = SimpleNamespace(bot=SimpleNamespace(set_my_commands=set_commands))

    with pytest.raises(TelegramError, match="default unavailable"):
        asyncio.run(bot.publish_bot_commands(application))
    set_commands.assert_awaited_once()