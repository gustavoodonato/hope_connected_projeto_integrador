(() => {
    // ajuste aos valores reais do StatusDisponibilidadeEnum do back-end
    const STATUS_DISPONIVEL = "Disponível";
    const STATUS_INDISPONIVEL = "Inativa";
    const STATUS_EM_USO = "Em Uso";

    const lista = () => document.getElementById("lista-minhas-impressoras");
    const vazio = () => document.getElementById("vazio-minhas-impressoras");

    // ---------- exclusão ----------
    let impressoraParaExcluir = null;

    // guarda qual impressora foi escolhida quando o botão "Excluir Impressora" é clicado
    document.addEventListener("click", (e) => {
        const botaoExcluir = e.target.closest(".btn-excluir-impressora");
        if (!botaoExcluir) return;

        const card = botaoExcluir.closest("li[data-impressora-id]");
        impressoraParaExcluir = card ? card.dataset.impressoraId : null;
    });

    // confirma a exclusão ao clicar em "Sim, quero excluir"
    document.addEventListener("click", async (e) => {
        const botaoConfirmar = e.target.closest("#btn-confirmar-exclusao");
        if (!botaoConfirmar || !impressoraParaExcluir) return;

        botaoConfirmar.disabled = true;
        const resultado = await excluirImpressora(impressoraParaExcluir);
        botaoConfirmar.disabled = false;

        if (resultado.ok) {
            const modalEl = botaoConfirmar.closest(".modal");
            bootstrap.Modal.getOrCreateInstance(modalEl).hide();
            impressoraParaExcluir = null;
            carregarMinhasImpressoras();
        } else {
            alert(mensagemDoBackend(resultado));
            console.error("Erro ao excluir impressora:", resultado.status, resultado.corpo);
        }
    });

    // monta o card: nome, tecnologia, interruptor e menu "..."
    function criarCard(impressora) {
        const item = document.createElement("li");
        item.className = "card hc-card px-3 py-2 d-flex flex-row align-items-center gap-3";
        item.dataset.impressoraId = impressora.id;

        const nome = document.createElement("span");
        nome.className = "flex-grow-1";
        nome.textContent = `Impressora ${impressora.marca_modelo}`;

        const tecnologia = document.createElement("span");
        tecnologia.className = "text-body-secondary hc-col-tecnologia";
        tecnologia.textContent = impressora.tecnologia;

        // interruptor de disponibilidade
        const wrapper = document.createElement("div");
        wrapper.className = "form-check form-switch mb-0 hc-switch";

        let controle;

        if (impressora.status_disponibilidade === STATUS_EM_USO) {
            controle = document.createElement("span");
            controle.className = "text-danger fw-bold hc-status-em-uso";
            controle.textContent = "Em Uso";
        } else {
            controle = document.createElement("div");
            controle.className = "form-check form-switch mb-0 hc-switch";

            const interruptor = document.createElement("input");
            interruptor.type = "checkbox";
            interruptor.className = "form-check-input";
            interruptor.role = "switch";
            interruptor.checked = impressora.status_disponibilidade === STATUS_DISPONIVEL;
            interruptor.setAttribute("aria-label", "Impressora disponível");
            interruptor.addEventListener("change", () => alternarDisponibilidade(impressora, interruptor));

            controle.appendChild(interruptor);
        }

        const opcoes = document.createElement("hc-botao-options");
        opcoes.dataset.impressoraId = impressora.id;

        item.append(nome, tecnologia, controle, opcoes);
        return item;
    }

// usa a mensagem do back-end; se não houver, cai na mensagem padrão por status
    function mensagemDoBackend(resultado) {
        const corpo = resultado.corpo;
        const texto = typeof corpo === "string" ? corpo : corpo && (corpo.message || corpo.error);
        return texto || mensagemDeErro(resultado);
    }

    // liga/desliga a disponibilidade; se o back-end recusar, volta ao estado anterior
    async function alternarDisponibilidade(impressora, interruptor) {
        const novo = interruptor.checked ? STATUS_DISPONIVEL : STATUS_INDISPONIVEL;
        interruptor.disabled = true;

        const resultado = await atualizarImpressora(impressora.id, { status_disponibilidade: novo });

        if (resultado.ok) {
            impressora.status_disponibilidade = novo;
        } else {
            interruptor.checked = !interruptor.checked;
            alert(mensagemDoBackend(resultado));
            console.error("Erro ao atualizar impressora:", resultado.status, resultado.corpo);
        }
        interruptor.disabled = false;
    }

    // busca as impressoras da empresa logada e desenha a lista
    async function carregarMinhasImpressoras() {
        const ul = lista();
        
        const aviso = vazio();
        if (!ul || !aviso) return;

        ul.replaceChildren();
        aviso.classList.add("d-none");

        const resultado = await listarMinhasImpressoras();

        if (!resultado.ok) {
            aviso.textContent = mensagemDoBackend(resultado);
            aviso.classList.remove("d-none");
            return;
        }

        const impressoras = resultado.corpo.impressoras || [];
        window.impressorasCarregadas = impressoras;

        aviso.textContent = "Nenhuma impressora cadastrada ainda.";
        aviso.classList.toggle("d-none", impressoras.length > 0);

        impressoras.forEach((impressora) => ul.appendChild(criarCard(impressora)));
    }

    // recarrega sempre que a aba "Minhas Impressoras" for exibida
    const aba = document.getElementById("aba-impressoras");
    if (aba) aba.addEventListener("shown.bs.tab", carregarMinhasImpressoras);

    window.carregarMinhasImpressoras = carregarMinhasImpressoras;
})();

const tituloModal = document.getElementById('titulo-modal-impressora');
const btnSalvar = document.getElementById('btn-salvar-impressora');
const formImpressora = document.getElementById('form-impressora');

// Quando clicar em "Adicionar uma impressora" (ajuste o seletor do seu botão laranja)
document.querySelector('[data-bs-target="#modal-impressora"]:not(.btn-editar-impressora)')?.addEventListener('click', () => {
    formImpressora.reset();
    tituloModal.textContent = 'Adicione uma Impressora';
    btnSalvar.innerHTML = '<i class="bi bi-plus-lg"></i> Adicionar';
});

// Quando clicar em "Editar Impressora" no menu dos 3 pontinhos
document.querySelectorAll('.btn-editar-impressora').forEach(botao => {
    botao.addEventListener('click', () => {
        tituloModal.textContent = 'Editar Impressora';
        btnSalvar.innerHTML = '<i class="bi bi-check-lg"></i> Atualizar';
        
        // Aqui você pode preencher os inputs com os dados da impressora selecionada
    });
});

