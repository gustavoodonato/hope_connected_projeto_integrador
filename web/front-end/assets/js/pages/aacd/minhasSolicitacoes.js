(() => {
    const lista = () => document.getElementById("lista-solicitacoes-solicitante");
    const vazio = () => document.getElementById("vazio-solicitacoes-solicitante");

    // cor de fundo de cada prioridade (valores exatos do PrioridadeSolicitacaoEnum)
    const COR_PRIORIDADE = {
        "Baixa": "text-bg-success",   // verde
        "Média": "text-bg-warning",   // amarelo
        "Alta":  "text-bg-danger",    // vermelho
    };

    // campos reais confirmados no console; nomes = mapa id -> nome da empresa
    function lerCampos(s, nomes) {
        const idEmpresa = s.id_usuario_destinatario;
        return {
            numero: s.id,
            produto: s.nome_peca,
            empresa: idEmpresa == null ? "Aguardando" : (nomes.get(idEmpresa) ?? `Empresa ${idEmpresa}`),
            prioridade: s.prioridade,
            status: s.status,
            data: s.data_criacao,
        };
    }

    function formatarData(valor) {
        if (!valor) return "-";
        const [ano, mes, dia] = String(valor).slice(0, 10).split("-");
        if (!ano || !mes || !dia) return String(valor);
        return `${dia}/${mes}/${ano}`;
    }

    // cria uma célula; o rótulo só aparece no celular, onde o cabeçalho some
    function criarCelula(rotulo, texto, extra = "") {
        const celula = document.createElement("span");
        celula.className = `text-break ${extra}`.trim();

        const rotuloEl = document.createElement("small");
        rotuloEl.className = "d-md-none text-body-secondary me-1";
        rotuloEl.textContent = `${rotulo}:`;

        celula.append(rotuloEl, document.createTextNode(texto ?? "-"));
        return celula;
    }

    // célula da prioridade: badge com cor de fundo
    function criarCelulaPrioridade(prioridade) {
        const celula = document.createElement("span");

        const rotuloEl = document.createElement("small");
        rotuloEl.className = "d-md-none text-body-secondary me-1";
        rotuloEl.textContent = "Prioridade:";

        const badge = document.createElement("span");
        badge.className = `badge ${COR_PRIORIDADE[prioridade] ?? "text-bg-secondary"}`;
        badge.textContent = prioridade ?? "-";

        celula.append(rotuloEl, badge);
        return celula;
    }

    function criarLinha(solicitacao, nomes) {
        const c = lerCampos(solicitacao, nomes);

        const item = document.createElement("li");
        item.className = "card hc-card hc-grid-solic px-3 py-2";
        item.dataset.solicitacaoId = c.numero;

        item.append(
            criarCelula("Nº", c.numero),
            criarCelula("Produto", c.produto, "fw-bold"),
            criarCelula("Empresa", c.empresa),
            criarCelulaPrioridade(c.prioridade),
            criarCelula("Status", c.status),
            criarCelula("Data de Emissão", formatarData(c.data)),
        );
        return item;
    }

    // busca as empresas e monta o mapa id -> nome (se falhar, devolve mapa vazio)
    async function carregarNomesEmpresas() {
        const resultado = await listarEmpresas();
        const empresas = resultado.ok ? (resultado.corpo.users || []) : [];
        return new Map(empresas.map((e) => [e.id, e.nome]));
    }

    async function carregarMinhasSolicitacoes() {
        const ul = lista();
        const aviso = vazio();
        if (!ul || !aviso) return;

        ul.replaceChildren();
        aviso.classList.add("d-none");

        // as duas consultas rodam em paralelo
        const [resultado, nomes] = await Promise.all([
            listarMinhasSolicitacoes(),
            carregarNomesEmpresas(),
        ]);

        if (!resultado.ok) {
            aviso.textContent = mensagemDeErro(resultado);
            aviso.classList.remove("d-none");
            console.error("Erro ao listar solicitações:", resultado.status, resultado.corpo);
            return;
        }

        const solicitacoes = resultado.corpo.solicitacoes || [];

        aviso.textContent = "Você ainda não fez nenhuma solicitação.";
        aviso.classList.toggle("d-none", solicitacoes.length > 0);

        solicitacoes.forEach((s) => ul.appendChild(criarLinha(s, nomes)));
    }

    // recarrega sempre que a aba for exibida
    const aba = document.getElementById("aba-solicitacoes-solicitante");
    if (aba) aba.addEventListener("shown.bs.tab", carregarMinhasSolicitacoes);

    window.carregarMinhasSolicitacoes = carregarMinhasSolicitacoes;
})();