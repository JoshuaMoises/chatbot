import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler, CallbackContext

ESPERANDO_OPCAO, ESPERANDO_NUM_PEDIDO, ESPERANDO_MOTIVO_DEVOLUCAO = range(3)

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

pedidos_simulados = {
    'PED123': {'status': 'Em trânsito para São Paulo', 'data': '15/10/2023'},
    'PED456': {'status': 'Entregue', 'data': '10/10/2023'},
    'PED789': {'status': 'Aguardando pagamento', 'data': '20/10/2023'}
}

def menu_keyboard():
    keyboard = [
        [KeyboardButton("1. Rastrear Pedido"), KeyboardButton("2. Solicitar Devolução")],
        [KeyboardButton("3. Suporte Técnico"), KeyboardButton("4. Falar com Atendente")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia a conversa e mostra o menu."""
    await update.message.reply_text(
        'Olá! Bem-vindo ao Atendimento da Eletrônicos Rápido. 😊\n'
        'Como posso ajudar você hoje? Escolha uma opção:',
        reply_markup=menu_keyboard()
    )
    return ESPERANDO_OPCAO

async def processar_opcao(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Processa a seleção do menu."""
    texto = update.message.text
    if texto == "1. Rastrear Pedido":
        await update.message.reply_text("Por favor, informe o número do seu pedido (ex: PED123):")
        return ESPERANDO_NUM_PEDIDO
    elif texto == "2. Solicitar Devolução":
        await update.message.reply_text("Informe o número do seu pedido para devolução:")
        context.user_data['acao'] = 'devolucao'
        return ESPERANDO_NUM_PEDIDO
    elif texto == "3. Suporte Técnico":
        await update.message.reply_text(
            "Aqui vão algumas FAQs comuns:\n"
            "- Como resetar o smartphone? Desligue, segure power + volume down por 10s.\n"
            "- Problema com carregador? Verifique a porta USB.\n"
            "Se não resolveu, escolha outra opção."
        )
        return ESPERANDO_OPCAO
    elif texto == "4. Falar com Atendente":
        await update.message.reply_text(
            "Entendi! Um atendente humano entrará em contato em até 24h. "
            "Deixe seu e-mail ou telefone para agilizar: (responda aqui)"
        )
        
        return ConversationHandler.END
    else:
        await update.message.reply_text("Opção inválida. Escolha novamente:", reply_markup=menu_keyboard())
        return ESPERANDO_OPCAO

async def lidar_com_num_pedido(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Processa o número do pedido para rastreio ou devolução."""
    num_pedido = update.message.text.upper().strip()
    
    if num_pedido in pedidos_simulados:
        info = pedidos_simulados[num_pedido]
        
        if context.user_data.get('acao') == 'devolucao':
            await update.message.reply_text(
                f"Solicitação de devolução para {num_pedido} registrada!\n"
                f"Status atual: {info['status']}\n"
                "Agora, informe o motivo da devolução:"
            )
            context.user_data['num_pedido'] = num_pedido
            return ESPERANDO_MOTIVO_DEVOLUCAO
        else:
            await update.message.reply_text(
                f"Status do pedido {num_pedido}:\n"
                f"{info['status']}\n"
                f"Data: {info['data']}\n"
                "Precisa de mais ajuda? Volte ao menu com /start."
            )
    else:
        await update.message.reply_text("Pedido não encontrado. Verifique o número e tente novamente.")
    
    await update.message.reply_text("Escolha outra opção:", reply_markup=menu_keyboard())
    return ESPERANDO_OPCAO

async def lidar_com_motivo_devolucao(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Registra o motivo da devolução."""
    motivo = update.message.text
    num_pedido = context.user_data.get('num_pedido', 'Desconhecido')

    await update.message.reply_text(
        f"Devolução para {num_pedido} registrada com motivo: '{motivo}'.\n"
        "Você receberá um e-mail com instruções em breve. Obrigado!"
    )
    del context.user_data['acao']
    del context.user_data['num_pedido']
    
    await update.message.reply_text("Precisa de mais ajuda? Volte ao menu com /start.")
    return ConversationHandler.END

async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancela a conversa atual."""
    await update.message.reply_text("Operação cancelada. Digite /start para recomeçar.")
    return ConversationHandler.END

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.warning('Update "%s" caused error "%s"', update, context.error)

def main() -> None:
    """Inicia o bot."""
    TOKEN = 'SEU_TOKEN_AQUI'  
    
    application = Application.builder().token(TOKEN).build()
    
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            ESPERANDO_OPCAO: [MessageHandler(filters.TEXT & ~filters.COMMAND, processar_opcao)],
            ESPERANDO_NUM_PEDIDO: [MessageHandler(filters.TEXT & ~filters.COMMAND, lidar_com_num_pedido)],
            ESPERANDO_MOTIVO_DEVOLUCAO: [MessageHandler(filters.TEXT & ~filters.COMMAND, lidar_com_motivo_devolucao)],
        },
        fallbacks=[CommandHandler('cancel', cancelar)],
    )
    
    application.add_handler(conv_handler)
    application.add_error_handler(error_handler)
    
    print("Bot de Atendimento iniciado! Pressione Ctrl+C para parar.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()