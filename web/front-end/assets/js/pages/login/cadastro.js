(() => {
    const formCadastrar = document.getElementById("form-cadastrar");
    const camposCadastro = formCadastrar.elements;
    const blocoFornecedor = document.getElementById("campos-fornecedor");
    const caixaErro = document.getElementById("erro-cadastro");

    // DOMINIO_AACD = create_user_usecase.py
    const DOMINIO_AACD = "@aacd.org.br";
    const ehAACD = (email) => email.trim().toLowerCase().endsWith(DOMINIO_AACD);

    function mostrarErroCampo(campo, mensagem) {
        campo.classList.add("is-invalid");
        campo.parentElement.querySelector(".invalid-feedback").textContent = mensagem;
    }

    function limparErros() {
        formCadastrar.querySelectorAll(".is-invalid")
            .forEach((campo) => campo.classList.remove("is-invalid"));
        caixaErro.classList.add("d-none");
    }

    // mostra campos da empresa quando o e-mail não for da AACD
    camposCadastro["email"].addEventListener("input", () => {
        const email = camposCadastro["email"].value.trim();
        blocoFornecedor.classList.toggle("d-none", !(email.includes("@") && !ehAACD(email)));
    });

    formCadastrar.addEventListener("submit", async (event) => {
        event.preventDefault();
        limparErros();

        const nome = camposCadastro["nome"].value.trim();
        const email = camposCadastro["email"].value.trim();
        const senha = camposCadastro["senha"].value;
        const fornecedor = !ehAACD(email);

        // validação rápida no front
        let valido = true;
        const exigir = (nomeCampo) => {
            if (!camposCadastro[nomeCampo].value.trim()) {
                mostrarErroCampo(camposCadastro[nomeCampo], "Campo obrigatório.");
                valido = false;
            }
        };

        exigir("nome");
        exigir("email");
        if (senha.length < 6) {
            mostrarErroCampo(camposCadastro["senha"], "A senha precisa ter pelo menos 6 caracteres.");
            valido = false;
        }
        if (senha !== camposCadastro["confirmar"].value) {
            mostrarErroCampo(camposCadastro["confirmar"], "As senhas não conferem.");
            valido = false;
        }
        if (fornecedor) {
            ["phone", "cep", "logradouro", "numero", "bairro", "cidade", "estado"].forEach(exigir);
        }
        if (!valido) return;

        // o back-end decide pelo e-mail
        const dados = { nome, email, senha };
        if (fornecedor) {
            dados.phone = camposCadastro["phone"].value.trim();
            dados.endereco = {
                cep: camposCadastro["cep"].value.trim(),
                logradouro: camposCadastro["logradouro"].value.trim(),
                numero: camposCadastro["numero"].value.trim(),
                complemento: camposCadastro["complemento"].value.trim() || null,
                bairro: camposCadastro["bairro"].value.trim(),
                cidade: camposCadastro["cidade"].value.trim(),
                estado: camposCadastro["estado"].value.trim(),
            };
        }

        const botao = formCadastrar.querySelector("button[type='submit']");
        botao.disabled = true;

        try {
            const resultado = await criarUsuario(dados);

            if (resultado.ok) {
                formCadastrar.reset();
                blocoFornecedor.classList.add("d-none");

                // para aba "Entrar" com e-mail preenchido
                const formLogin = document.getElementById("form-login");
                formLogin.elements["email"].value = email;
                bootstrap.Tab.getOrCreateInstance(document.getElementById("aba-entrar")).show();
                formLogin.elements["senha"].focus();
                return;
            }

            if (resultado.status === 409) {
                mostrarErroCampo(camposCadastro["email"], "Este e-mail já está cadastrado.");
                return;
            }

            caixaErro.textContent = mensagemDeErro(resultado);
            caixaErro.classList.remove("d-none");
            console.error("Erro do back-end:", resultado.status, resultado.corpo);
        } finally {
            botao.disabled = false;
        }
    });
})();