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

    function mostrarErro(texto) {
        caixaErro.textContent = texto;
        caixaErro.classList.remove("d-none");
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

        const nome = campo("campo-marca");
        const tipo = campo("campo-tipo");
        const material = campo("campo-material");
        const eixos = { x_mm: campo("campo-x"), y_mm: campo("campo-y"), z_mm: campo("campo-z") };

        // validação rápida no front (o back-end valida de novo)
        let valido = true;
        if (!nome.value.trim()) { nome.classList.add("is-invalid"); valido = false; }
        if (!tipo.value)        { tipo.classList.add("is-invalid"); valido = false; }
        if (!material.value)   { material.classList.add("is-invalid"); valido = false; }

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
            mostrarErro("Informe os eixos X, Y e Z com números maiores que zero.");
            valido = false;
        }
        if (!valido) return;

        // sem id do dono: o back-end pega pelo token
        const dados = {
            marca_modelo: nome.value.trim(),
            tecnologia: tipo.value,
            material: material.value,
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

            mostrarErro(mensagemDoBackend(resultado));
            console.error("Erro ao criar impressora:", resultado.status, resultado.corpo);
        } finally {
            botao.disabled = false;
        }
    });

    // ao fechar o modal, limpa campos e erros
    modalEl.addEventListener("hidden.bs.modal", () => {
        form.reset();
        limparErros();
    });
})();