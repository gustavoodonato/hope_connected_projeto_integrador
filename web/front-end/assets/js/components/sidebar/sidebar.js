class Sidebar extends HTMLElement {
    connectedCallback() {
        this.innerHTML = `
            <aside class="sidebar">
                <nav class="d-flex flex-sm-column justify-content-around justify-content-sm-start align-items-center gap-sm-2 h-100 py-2 py-sm-4">
                    <a href="#" data-tela="perfil" class="hc-side-item"><i class="bi bi-person"></i><span>Perfil</span></a>
                    <a href="#" data-tela="inicio" class="hc-side-item"><i class="bi bi-house"></i><span>Início</span></a>
                    <a href="#sobre-nos" data-tela="sobre-nos" class="hc-side-item"><i class="bi bi-info-square"></i><span>Sobre</span></a>
                    <a href="#" data-tela="suporte" class="hc-side-item"><i class="bi bi-question-square"></i><span>Suporte</span></a>

                    <a href="#" data-acao="sair" class="hc-side-item mt-sm-auto"><i class="bi bi-box-arrow-left"></i><span>Sair</span></a>
                </nav>
            </aside>
        `;
    }
}

customElements.define("hc-sidebar", Sidebar);