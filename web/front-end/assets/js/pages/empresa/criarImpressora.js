(() => {
    const form = document.getElementById("form-impressora");
    const modalEl = document.getElementById("modal-impressora");
    const caixaErro = document.getElementById("erro-impressora");
    if (!form || !modalEl) return;

    const campo = (id) => document.getElementById(id);

    function limparErros() {
        form.querySelectorAll(".is-invalid").forEach((c) => c.classList.remove("is-invalid"));
        caixaErro.classList.add("d-none");
    }

    // marca o campo em vermelho e, se houver .invalid-feedback ao lado, troca o texto
    function marcarInvalido(el, texto) {
        el.classList.add("is-invalid");
        const feedback = el.parentElement.querySelector(".invalid-feedback");
        if (feedback && texto) feedback.textContent = texto;
    }

    // usa a mensagem do back-end (ex.: "Field tecnologia is not valid") quando existir
    function mensagemDoBackend(resultado) {
        const corpo = resultado.corpo;
        const texto = typeof corpo === "string" ? corpo : corpo && (corpo.message || corpo.error);
        return texto || mensagemDeErro(resultado);
    }

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        limparErros();

        const marca = campo("campo-marca");
        const tipo = campo("campo-tipo");
        const modelo = campo("campo-modelo");
        const eixos = { x: campo("campo-x"), y: campo("campo-y"), z: campo("campo-z") };

        // validação rápida no front (o back-end valida de novo)
        let valido = true;
        if (!marca.value.trim()) { marcarInvalido(marca); valido = false; }
        if (!tipo.value)         { marcarInvalido(tipo);  valido = false; }
        if (!modelo.value.trim()) { marcarInvalido(modelo); valido = false; }

        // o back-end exige volume_impressao, então os três eixos são obrigatórios
        const volume = {};
        let volumeInvalido = false;
        for (const [eixo, el] of Object.entries(eixos)) {
            const numero = Number(el.value);
            if (!el.value || Number.isNaN(numero) || numero <= 0) {
                el.classList.add("is-invalid");
                volumeInvalido = true;
            }
            volume[eixo] = numero;
        }
        if (volumeInvalido) {
            caixaErro.textContent = "Informe os eixos X, Y e Z com números maiores que zero.";
            caixaErro.classList.remove("d-none");
            valido = false;
        }
        if (!valido) return;

        // o back-end recebe um único campo marca_modelo e pega o dono pelo token
        const dados = {
            marca_modelo: `${marca.value.trim()} ${modelo.value.trim()}`,
            tecnologia: tipo.value,
            volume_impressao: volume,
        };

        const botao = form.querySelector("button[type='submit']");
        botao.disabled = true;

        try {
            const resultado = await criarImpressora(dados);

            if (resultado.ok) {
                form.reset();
                bootstrap.Modal.getOrCreateInstance(modalEl).hide();
                if (window.carregarMinhasImpressoras) window.carregarMinhasImpressoras();
                return;
            }

            caixaErro.textContent = mensagemDoBackend(resultado);
            caixaErro.classList.remove("d-none");
            console.error("Erro ao criar impressora:", resultado.status, resultado.corpo);
        } finally {
            botao.disabled = false;
        }
    });

    // ao fechar o modal, limpa os campos e os erros
    modalEl.addEventListener("hidden.bs.modal", () => {
        form.reset();
        limparErros();
    });
})();