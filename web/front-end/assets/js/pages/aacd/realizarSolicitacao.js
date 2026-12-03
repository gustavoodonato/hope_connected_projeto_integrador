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
    
        escolher.addEventListener("click", () => escolherImpressora(impressora, empresa));
        escolher.dataset.bsToggle = "modal";
        escolher.dataset.bsTarget = "#modal-solicitacao";
        
        item.append(nome, tecnologia, escolher);
        return item;
    }

    // clicar "Escolher Impressora"
    function escolherImpressora(impressora, empresa) {
        console.log("Impressora escolhida:", impressora.id, "da empresa", empresa.id);
        // aqui entra o próximo passo do fluxo de solicitação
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

        // abre a tela com as impressoras da empresa
        botao.addEventListener("click", () => abrirListaImpressoras(empresa));

        atualizarBotao(botao, empresa.id);
        return botao;
    }

    // única função que fica visível para os outros arquivos
    window.criarBotaoImpressoras = criarBotaoImpressoras;
})();