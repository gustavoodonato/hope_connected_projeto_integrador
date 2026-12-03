(() => {
    // texto do botão
    function textoImpressoras(qtd) {
        return qtd === 1
            ? "1 Impressora Disponível"
            : `${qtd} Impressoras Disponíveis`;
    }
    
    // extrai a lista de impressoras, qualquer que seja o formato da resposta
    function extrairImpressoras(corpo) {
        if (Array.isArray(corpo)) return corpo;
        if (corpo && Array.isArray(corpo.impressoras)) return corpo.impressoras;
        if (corpo && Array.isArray(corpo.items)) return corpo.items;
        return [];
    }

    // busca quantidade na API e atualiza botão
    async function atualizarBotao(botao, empresaId) {
        const resultado = await listarImpressoras(empresaId);   // vem do api.js

        if (!resultado.ok) {
            botao.textContent = "Indisponível";
            botao.disabled = true;
            return;
        }

        const qtd = resultado.corpo.impressoras.length;
        botao.textContent = textoImpressoras(qtd);
        botao.disabled = qtd === 0;
    }

    // monta o card de uma impressora
    function criarCardImpressora(impressora, empresa) {
        const item = document.createElement("li");
        item.className = "card hc-card px-3 py-2 d-flex flex-row align-items-center gap-3";
        item.dataset.impressoraId = impressora.id;

        // nome: ocupa o espaço que sobrar
        const nome = document.createElement("span");
        nome.className = "flex-grow-1 fw-bold";
        nome.textContent = `Impressora ${impressora.marca_modelo}`;

        // tecnologia: coluna de largura fixa para alinhar entre os cards
        const tecnologia = document.createElement("span");
        tecnologia.className = "text-body-secondary hc-col-tecnologia";
        tecnologia.textContent = impressora.tecnologia;

        // botão laranja
        const escolher = document.createElement("button");
        escolher.type = "button";
        escolher.className = "btn hc-abas botaoImpressora";
        escolher.textContent = "Escolher Impressora";

        escolher.dataset.bsToggle = "modal";
        escolher.dataset.bsTarget = "#modal-solicitacao";
        escolher.dataset.empresaId = empresa.id;
        escolher.dataset.impressoraId = impressora.id;
        
        item.append(nome, tecnologia, escolher);
        return item;
    }
    
    // mostra o aviso verde no canto da tela
    function mostrarSucesso(texto) {
        const toastEl = document.getElementById("toast-sucesso");
        if (!toastEl) return;
        document.getElementById("toast-sucesso-texto").textContent = texto;
        bootstrap.Toast.getOrCreateInstance(toastEl, { delay: 4000 }).show();
    }
    
    // ---------- tela lista-impressoras-empresa ----------
    async function abrirListaImpressoras(empresa) {
        const titulo = document.getElementById("titulo-impressoras-empresa");
        const listaEl = document.getElementById("itens-impressoras");
        const vazio = document.getElementById("vazio-impressoras");

        titulo.textContent = `Impressoras de ${empresa.nome}`;
        listaEl.replaceChildren();
        vazio.classList.add("d-none");
        
        mostrarTela("lista-impressoras-empresa");
        
        const resultado = await listarImpressoras(empresa.id);

        if (!resultado.ok) {
            vazio.textContent = mensagemDeErro(resultado);
            vazio.classList.remove("d-none");
            return;
        }

        const corpo = resultado.corpo;
        const impressoras = extrairImpressoras(corpo);

        vazio.textContent = "Nenhuma impressora disponível.";
        vazio.classList.toggle("d-none", impressoras.length > 0);


        impressoras.forEach((impressora) => {
            listaEl.appendChild(criarCardImpressora(impressora, empresa));
        });
    }

    // cria o botão de uma empresa e busca do número
    function criarBotaoImpressoras(empresa) {
        const botao = document.createElement("button");
        botao.type = "button";
        botao.className = "btn hc-abas botaoImpressora";
        botao.dataset.empresaId = empresa.id;
        botao.textContent = "Carregando...";

        botao.addEventListener("click", () => abrirListaImpressoras(empresa));

        atualizarBotao(botao, empresa.id);
        return botao;
    }
    // ---------- modal de solicitação ----------
    const modalSolicitacao = document.getElementById("modal-solicitacao");
    const formSolicitacao = document.getElementById("form-solicitacao");
    let empresaSelecionada = null;
    let impressoraSelecionada = null;

    if (modalSolicitacao && formSolicitacao) {
        const campo = (id) => document.getElementById(id);

        const caixaErro = document.createElement("div");
        caixaErro.className = "alert alert-danger d-none mb-0 mt-3";
        formSolicitacao.querySelector(".text-end").before(caixaErro);

        function limparErros() {
            formSolicitacao.querySelectorAll(".is-invalid").forEach((c) => c.classList.remove("is-invalid"));
            caixaErro.classList.add("d-none");
        }

        function mostrarErro(texto) {
            caixaErro.textContent = texto;
            caixaErro.classList.remove("d-none");
        }

        function mensagemDoBackend(resultado) {
            const corpo = resultado.corpo;
            const texto = typeof corpo === "string" ? corpo : corpo && (corpo.message || corpo.error);
            return texto || mensagemDeErro(resultado);
        }

        modalSolicitacao.addEventListener("show.bs.modal", (event) => {
            const botao = event.relatedTarget;
            empresaSelecionada = botao ? botao.dataset.empresaId : null;
            impressoraSelecionada = botao ? botao.dataset.impressoraId : null;
        });

        campo("campo-arquivo").addEventListener("change", (e) => {
            const EXTENSOES_ACEITAS = [".stl", ".obj", ".3mf", ".step"];
            const arquivo = e.target.files[0];
            if (arquivo) {
                const ext = arquivo.name.slice(arquivo.name.lastIndexOf(".")).toLowerCase();
                if (!EXTENSOES_ACEITAS.includes(ext)) {
                    mostrarErro(`Formato não aceito. Use: ${EXTENSOES_ACEITAS.join(", ")}`);
                    e.target.value = "";
                    campo("nome-arquivo-selecionado").textContent = "Upload de arquivo";
                    return;
                }
            }
            limparErros();
            campo("nome-arquivo-selecionado").textContent = arquivo ? arquivo.name : "Upload de arquivo";
        });

        formSolicitacao.addEventListener("submit", async (event) => {
            event.preventDefault();
            limparErros();

            const produto = campo("campo-produto");
            const prioridade = campo("campo-prioridade");
            const quantidade = campo("campo-quantidade");
            const descricao = campo("campo-descricao");
            const arquivo = campo("campo-arquivo").files[0];

            let valido = true;
            if (!produto.value.trim()) { produto.classList.add("is-invalid"); valido = false; }
            if (!prioridade.value)     { prioridade.classList.add("is-invalid"); valido = false; }
            const qtd = Number(quantidade.value);
            if (!Number.isInteger(qtd) || qtd < 1) { quantidade.classList.add("is-invalid"); valido = false; }
            if (!arquivo) { mostrarErro("Anexe o arquivo 3D."); valido = false; }
            if (!valido) return;

            // nomes lidos pelo controller; material_requerido fica de fora (back-end grava None)
            const dados = new FormData();
            dados.append("nome_peca", produto.value.trim());
            dados.append("quantidade", String(qtd));
            dados.append("prioridade", prioridade.value);
            dados.append("id_impressora", impressoraSelecionada);
            if (descricao.value.trim()) dados.append("descricao", descricao.value.trim());
            dados.append("arquivo_3d", arquivo);

            const botao = formSolicitacao.querySelector("button[type='submit']");
            botao.disabled = true;

            try {
                const resultado = await criarSolicitacao(dados);

                if (resultado.ok) {
                    formSolicitacao.reset();
                    campo("nome-arquivo-selecionado").textContent = "Upload de arquivo";
                    bootstrap.Modal.getOrCreateInstance(modalSolicitacao).hide();

                    irPara("inicio");   // vem do login.js (window.irPara): volta à área do AACD
                    mostrarSucesso("Solicitação enviada com sucesso!");
                    return;
                }

                mostrarErro(mensagemDoBackend(resultado));
                console.error("Erro ao criar solicitação:", resultado.status, resultado.corpo);
            } finally {
                botao.disabled = false;
            }
        });

        modalSolicitacao.addEventListener("hidden.bs.modal", () => {
            formSolicitacao.reset();
            limparErros();
            empresaSelecionada = null;
        });
    }

    // única função que fica visível para os outros arquivos
    window.criarBotaoImpressoras = criarBotaoImpressoras;
})();