/**
 * Copy to Server-Refactor/src/services/aiAssistant.js
 *
 * In socketHandlers.js send_message, after the private-chat emit (receiverId branch),
 * fire-and-forget:
 *
 *   const { maybeReplyToUser } = require('../services/aiAssistant');
 *   maybeReplyToUser({ io, prisma, emitToUser, savedMessage, senderId, receiverId })
 *     .catch((err) => console.error('[ai] reply failed', err.message));
 *
 * Stays inert while AI_ASSISTANT_ENABLED is not "true" or AI_USER_ID is empty.
 * Does not change the APK: the assistant is a normal user_{id} DM.
 */

const AI_ENABLED = process.env.AI_ASSISTANT_ENABLED === 'true';
const AI_USER_ID = Number(process.env.AI_USER_ID || 0);
const AI_SERVICE_URL = (process.env.AI_SERVICE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');
const AI_SERVICE_TOKEN = process.env.AI_SERVICE_TOKEN || '';
const HISTORY_LIMIT = 10;

function isAssistantPeer(receiverId, senderId) {
    if (!AI_ENABLED || !AI_USER_ID || !AI_SERVICE_TOKEN) return false;
    if (Number(senderId) === AI_USER_ID) return false;
    return Number(receiverId) === AI_USER_ID;
}

async function fetchComplete({ userId, chatId, message, history }) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 25000);
    try {
        const res = await fetch(`${AI_SERVICE_URL}/v1/complete`, {
            method: 'POST',
            signal: controller.signal,
            headers: {
                Authorization: `Bearer ${AI_SERVICE_TOKEN}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: userId,
                chat_id: chatId,
                message,
                history,
            }),
        });
        if (res.status === 204) return null;
        if (!res.ok) {
            throw new Error(`complete ${res.status}`);
        }
        const body = await res.json();
        const text = (body && body.response) ? String(body.response).trim() : '';
        return text || null;
    } finally {
        clearTimeout(timer);
    }
}

async function maybeReplyToUser({ io, prisma, emitToUser, savedMessage, senderId, receiverId }) {
    if (!isAssistantPeer(receiverId, senderId)) return;
    if (!savedMessage || savedMessage.mediaUrl || savedMessage.isForwarded) return;
    const text = (savedMessage.text || '').trim();
    if (!text) return;

    const rows = await prisma.message.findMany({
        where: {
            channelId: null,
            chatId: null,
            OR: [
                { senderId, receiverId: AI_USER_ID },
                { senderId: AI_USER_ID, receiverId: senderId },
            ],
        },
        orderBy: { createdAt: 'desc' },
        take: HISTORY_LIMIT + 1,
        select: { id: true, text: true, senderId: true },
    });

    const history = rows
        .reverse()
        .filter((row) => row.id !== savedMessage.id && row.text)
        .map((row) => ({
            role: row.senderId === AI_USER_ID ? 'assistant' : 'user',
            content: row.text,
        }));

    let answer;
    try {
        answer = await fetchComplete({
            userId: senderId,
            chatId: `user_${AI_USER_ID}`,
            message: text,
            history,
        });
    } catch (err) {
        answer = 'Ассистент сейчас недоступен. Попробуйте позже.';
        console.error('[ai] complete failed', err.message);
    }
    if (!answer) return;

    const botMessage = await prisma.message.create({
        data: {
            text: answer,
            senderId: AI_USER_ID,
            receiverId: senderId,
            status: 'unread',
        },
        include: {
            sender: { select: { id: true, username: true } },
        },
    });

    const payload = {
        id: botMessage.id,
        text: botMessage.text,
        mediaUrl: botMessage.mediaUrl,
        mediaType: botMessage.mediaType,
        status: botMessage.status,
        createdAt: botMessage.createdAt,
        senderId: botMessage.senderId,
        receiverId: botMessage.receiverId,
        channelId: null,
        chatId: null,
        sender: botMessage.sender,
        activeChatId: `user_${AI_USER_ID}`,
        isForwarded: false,
    };

    emitToUser(io, senderId, 'receive_message', payload);
    emitToUser(io, senderId, 'chat_updated', {
        chatId: AI_USER_ID,
        lastMessage: payload,
    });
}

module.exports = { maybeReplyToUser, isAssistantPeer };
