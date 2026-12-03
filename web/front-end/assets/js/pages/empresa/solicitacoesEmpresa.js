(() => {
    // AJUSTE AQUI: textos de status do back-end (comparação sem acento e sem maiúsculas)
    const STATUS_ACEITAR = ["aberto"];
    const STATUS_PRODUCAO = ["em producao"];
    const STATUS_HISTORICO = ["concluida", "concluido", "recusada", "recusado", "cancelada"];

    const STATUS_AO_ACEITAR = "Em Produção";   // confirmado
    const STATUS_AO_RECUSAR = "Recusada";      // ainda suposição

    const COR_PRIORIDADE = { "Baixa": "text-bg-success", "Média": "text-bg-warning", "Alta": "text-bg-danger" };

    const $ = (id) => document.getElementById(id);
    const normalizar = (t) => String(t ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();

    const modalEl = $("modal-detalhe-solicitacao");
    let solicitacaoAberta = null;
    let mandantes = new Map();   // id -> email

    function grupoDe(solicitacao) {
        const s = normalizar(solicitacao.status);
        if (STATUS_ACEITAR.includes(s)) return "aceitar";
        if (STATUS_PRODUCAO.includes(s)) return "producao";
        if (STATUS_HISTORICO.includes(s)) return "historico";
        return null;
    }

    function formatarData(valor) {
        if (!valor) return "-";
        const [ano, mes, dia] = String(valor).slice(0, 10).split("-");
        return ano && mes && dia ? `${dia}/${mes}/${ano}` : String(valor);
    }

        function nomeMandante(s) {
        return mandantes.get(s.id_usuario_solicitante) ?? "Funcionário AACD";
    }

    function criarCelula(rotulo, texto, extra = "") {
        const celula = document.createElement("span");
        celula.className = `text-break ${extra}`.trim();
        const r = document.createElement("small");
        r.className = "d-md-none text-body-secondary me-1";
        r.textContent = `${rotulo}:`;
        celula.append(r, document.createTextNode(texto ?? "-"));
        return celula;
    }

    function criarCelulaPrioridade(prioridade) {
        const celula = document.createElement("span");
        const badge = document.createElement("span");
        badge.className = `badge ${COR_PRIORIDADE[prioridade] ?? "text-bg-secondary"}`;
        badge.textContent = prioridade ?? "-";
        celula.appendChild(badge);
        return celula;
    }

    // colunas: Nº, Produto, Mandante, Tipo, Prioridade, Data de Emissão
    function criarLinha(s) {
        const item = document.createElement("li");
        item.className = "card hc-card hc-grid-solic px-3 py-2";
        item.style.cursor = "pointer";
        item.tabIndex = 0;
        item.setAttribute("role", "button");
        item.dataset.solicitacaoId = s.id;

        item.append(
            criarCelula("Nº", s.id),
            criarCelula("Produto", s.nome_peca, "fw-bold"),
            criarCelula("Mandante", nomeMandante(s)),
            criarCelula("Tipo", s.material_requerido ?? "-"),   // AJUSTE: campo da coluna "Tipo"
            criarCelulaPrioridade(s.prioridade),
            criarCelula("Data de Emissão", formatarData(s.data_criacao)),
        );

        const abrir = () => abrirDetalhe(s);
        item.addEventListener("click", abrir);
        item.addEventListener("keydown", (e) => { if (e.key === "Enter") abrir(); });
        return item;
    }

    // ---------- modal ----------
    function abrirDetalhe(s) {
        solicitacaoAberta = s;
        $("erro-detalhe-solicitacao").classList.add("d-none");

        $("det-numero").value = `Nº ${String(s.id).padStart(2, "0")}`;
        $("det-produto").value = s.nome_peca ?? "";
        $("det-mandante").value = nomeMandante(s);
        $("det-volume").value = "";   // a solicitação não traz volume; preencha se o back-end passar a enviar
        $("det-descricao").value = s.descricao ?? "";

        const badge = $("det-prioridade");
        badge.className = `badge px-4 py-2 ${COR_PRIORIDADE[s.prioridade] ?? "text-bg-secondary"}`;
        badge.textContent = s.prioridade ?? "-";

        // só dá para aceitar/recusar o que ainda está aguardando
        $("det-acoes").classList.toggle("d-none", grupoDe(s) !== "aceitar");
        $("btn-baixar-arquivo").classList.toggle("d-none", grupoDe(s) !== "producao");
        $("btn-concluir-pedido").classList.toggle("d-none", grupoDe(s) !== "producao");

        bootstrap.Modal.getOrCreateInstance(modalEl).show();
    }

    function mensagemDoBackend(resultado) {
        const corpo = resultado.corpo;
        const texto = typeof corpo === "string" ? corpo : corpo && (corpo.message || corpo.error);
        return texto || mensagemDeErro(resultado);
    }

    async function responder(acao, botao) {
        if (!solicitacaoAberta || grupoDe(solicitacaoAberta) !== "aceitar") return;
        botao.disabled = true;

        const idRespondido = solicitacaoAberta.id;
        const resultado = await acao(idRespondido);
        botao.disabled = false;

        if (resultado.ok) {
            bootstrap.Modal.getOrCreateInstance(modalEl).hide();
            carregarSolicitacoesEmpresa();
            return;
        }
        const caixa = $("erro-detalhe-solicitacao");
        caixa.textContent = mensagemDoBackend(resultado);
        caixa.classList.remove("d-none");
        console.error("Erro ao responder solicitação:", resultado.status, resultado.corpo);
    }

    if (modalEl) {
        $("btn-aceitar-pedido").addEventListener("click", (e) =>
            responder((id) => responderSolicitacao(id, true), e.currentTarget));
        $("btn-recusar-pedido").addEventListener("click", (e) =>
            responder((id) => responderSolicitacao(id, false), e.currentTarget));

        $("btn-concluir-pedido").addEventListener("click", async (e) => {
            if (!solicitacaoAberta || grupoDe(solicitacaoAberta) !== "producao") return;
            const botao = e.currentTarget;
            botao.disabled = true;

            const resultado = await concluirSolicitacao(solicitacaoAberta.id);
            botao.disabled = false;

            if (resultado.ok) {
                bootstrap.Modal.getOrCreateInstance(modalEl).hide();
                carregarSolicitacoesEmpresa();
                return;
            }
            const caixa = $("erro-detalhe-solicitacao");
            caixa.textContent = mensagemDoBackend(resultado);
            caixa.classList.remove("d-none");
            console.error("Erro ao concluir solicitação:", resultado.status, resultado.corpo);
        });
        
        $("btn-baixar-arquivo").addEventListener("click", async (e) => {
            if (!solicitacaoAberta) return;
            const botao = e.currentTarget;
            botao.disabled = true;
            const resultado = await baixarArquivoSolicitacao(solicitacaoAberta.id);
            botao.disabled = false;

            if (!resultado.ok) {
                const caixa = $("erro-detalhe-solicitacao");
                caixa.textContent = mensagemDeErro(resultado);
                caixa.classList.remove("d-none");
                console.error("Erro ao baixar arquivo:", resultado.status);
                return;
            }

            const url = URL.createObjectURL(resultado.blob);
            const link = document.createElement("a");
            link.href = url;
            link.download = solicitacaoAberta.arquivo_3d?.nome_original ?? `solicitacao-${solicitacaoAberta.id}.stl`;
            document.body.appendChild(link);
            link.click();
            link.remove();
            URL.revokeObjectURL(url);
        });

        modalEl.addEventListener("hidden.bs.modal", () => { solicitacaoAberta = null; });
    }

    // ---------- listas ----------
    async function carregarMandantes(solicitacoes) {
        const ids = [...new Set(solicitacoes.map((s) => s.id_usuario_solicitante))];
        const respostas = await Promise.all(ids.map((id) => buscarUsuario(id)));
        mandantes = new Map();
        respostas.forEach((r, i) => {
            const usuario = r.ok ? (r.corpo.user ?? r.corpo) : null;
            if (usuario && usuario.nome) mandantes.set(ids[i], usuario.nome);
        });
    }

    function preencher(grupo, solicitacoes, textoVazio) {
        const ul = $(`lista-${grupo}-empresa`);
        const aviso = $(`vazio-${grupo}-empresa`);
        if (!ul || !aviso) return;
        ul.replaceChildren();
        solicitacoes.forEach((s) => ul.appendChild(criarLinha(s)));
        aviso.textContent = textoVazio;
        aviso.classList.toggle("d-none", solicitacoes.length > 0);
    }

    async function carregarSolicitacoesEmpresa() {
        const [novas, aceitas] = await Promise.all([
            listarSolicitacoesEmpresa(),
            listarSolicitacoesAceitas(),
        ]);

        if (!novas.ok || !aceitas.ok) {
            const falha = !novas.ok ? novas : aceitas;
            const aviso = $("vazio-aceitar-empresa");
            if (aviso) { aviso.textContent = mensagemDeErro(falha); aviso.classList.remove("d-none"); }
            console.error("Erro ao listar solicitações:", falha.status, falha.corpo);
            return;
        }

        const todas = [...(novas.corpo.solicitacoes || []), ...(aceitas.corpo.solicitacoes || [])];
        await carregarMandantes(todas);

        const porGrupo = { aceitar: [], producao: [], historico: [] };
        todas.forEach((s) => { const g = grupoDe(s); if (g) porGrupo[g].push(s); });

        preencher("aceitar", porGrupo.aceitar, "Nenhuma solicitação esperando aceite.");
        preencher("producao", porGrupo.producao, "Nenhuma solicitação em produção.");
        preencher("historico", porGrupo.historico, "Nenhuma solicitação concluída ou recusada.");

        const contador = $("contador-aceitar-empresa");
        if (contador) contador.textContent = porGrupo.aceitar.length;
    }

    const aba = $("aba-solicitacoes-empresa");
    if (aba) aba.addEventListener("shown.bs.tab", carregarSolicitacoesEmpresa);

    window.carregarSolicitacoesEmpresa = carregarSolicitacoesEmpresa;
})();