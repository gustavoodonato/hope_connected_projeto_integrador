(() => {
    const modalEl = document.getElementById("modal-atualizar-impressora");
    const form = document.getElementById("form-atualizar-impressora");
    const caixaErro = document.getElementById("erro-atualizar-impressora");
    if (!modalEl || !form) return;

    const campo = (id) => document.getElementById(id);
    let impressoraEditada = null;   // objeto completo da impressora escolhida

    function limparErros() {
        form.querySelectorAll(".is-invalid").forEach((c) => c.classList.remove("is-invalid"));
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

    // seleção: igual ao excluir, pelo botão clicado (delegação, funciona com cards criados depois)
    document.addEventListener("click", (e) => {
        const botao = e.target.closest(".btn-editar-impressora");
        if (!botao) return;

        const dono = botao.closest("hc-botao-options, li[data-impressora-id]");
        const id = dono ? dono.dataset.impressoraId : null;

        // busca os dados completos guardados pelo minhasImpressoras.js
        impressoraEditada = (window.impressorasCarregadas || []).find((i) => String(i.id) === String(id)) || null;
        preencherFormulario();
    });

    // preenche os campos com os dados atuais
    function preencherFormulario() {
        limparErros();
        if (!impressoraEditada) return;

        campo("atualizar-marca").value = impressoraEditada.marca_modelo;
        campo("atualizar-tipo").value = impressoraEditada.tecnologia;
        if (impressoraEditada.material) campo("atualizar-material").value = impressoraEditada.material;

        const v = impressoraEditada.volume_impressao || {};
        campo("atualizar-x").value = v.x_mm ?? "";
        campo("atualizar-y").value = v.y_mm ?? "";
        campo("atualizar-z").value = v.z_mm ?? "";
    }

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        limparErros();
        if (!impressoraEditada) return mostrarErro("Nenhuma impressora selecionada.");

        const nome = campo("atualizar-marca");
        const tipo = campo("atualizar-tipo");
        const material = campo("atualizar-material");
        const eixos = { x_mm: campo("atualizar-x"), y_mm: campo("atualizar-y"), z_mm: campo("atualizar-z") };

        let valido = true;
        if (!nome.value.trim()) { nome.classList.add("is-invalid"); valido = false; }
        if (!tipo.value)        { tipo.classList.add("is-invalid"); valido = false; }
        if (!material.value)   { material.classList.add("is-invalid"); valido = false; }
        const volume = {};
        for (const [chave, el] of Object.entries(eixos)) {
            const numero = Number(el.value);
            if (!el.value || Number.isNaN(numero) || numero <= 0) {
                el.classList.add("is-invalid");
                valido = false;
            }
            volume[chave] = numero;
        }
        if (!valido) return;

        const dados = {
            marca_modelo: nome.value.trim(),
            tecnologia: tipo.value,
            material: material.value,
            volume_impressao: volume,
        };

        const botao = form.querySelector("button[type='submit']");
        botao.disabled = true;

        try {
            const resultado = await atualizarImpressora(impressoraEditada.id, dados);

            if (resultado.ok) {
                bootstrap.Modal.getOrCreateInstance(modalEl).hide();
                if (window.carregarMinhasImpressoras) window.carregarMinhasImpressoras();
                return;
            }

            mostrarErro(mensagemDoBackend(resultado));
            console.error("Erro ao atualizar impressora:", resultado.status, resultado.corpo);
        } finally {
            botao.disabled = false;
        }
    });

    modalEl.addEventListener("hidden.bs.modal", () => {
        impressoraEditada = null;
        form.reset();
        limparErros();
    });
})();