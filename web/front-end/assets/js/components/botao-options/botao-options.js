class BotaoOptions extends HTMLElement {
    connectedCallback() {
        this.innerHTML = `
            <div class="dropdown">
                <!-- Botão dos 3 pontinhos -->
                <button class="btn btn-link text-dark p-0 border-0 shadow-none" type="button" 
                        data-bs-toggle="dropdown" aria-expanded="false">
                    <i class="bi bi-three-dots fs-4"></i>
                </button>
        
                <!-- Menu suspenso -->
                <ul class="dropdown-menu dropdown-menu-end shadow border-0 rounded-3 p-2" style="min-width: 210px;">
                    <li>
                        <button type="button" class="dropdown-item d-flex justify-content-between align-items-center py-2 rounded-2"
                                data-bs-toggle="modal" data-bs-target="#modal-excluir">
                            <span>Excluir Impressora</span>
                            <i class="bi bi-trash fs-5"></i>
                        </button>
                    </li>
                    <li><hr class="dropdown-divider my-1"></li>
                    <li>
                        <button type="button" class="dropdown-item d-flex justify-content-between align-items-center py-2 rounded-2 btn-editar-impressora"
                                data-bs-toggle="modal" data-bs-target="#modal-impressora">
                            <span>Editar Impressora</span>
                            <i class="bi bi-pencil fs-5"></i>
                        </button>
                    </li>
                </ul>
            </div>

            <div class="modal fade" id="modal-excluir" tabindex="-1" aria-labelledby="titulo-modal-excluir" aria-hidden="true">
                        <div class="modal-dialog modal-dialog-centered">
                            <div class="modal-content hc-card border-0 rounded-4 p-2">
                                
                                <div class="modal-header border-0 pb-0">
                                    <h2 class="hc-subtitulo modal-title fs-5 fw-bold" id="titulo-modal-excluir">Excluir Impressora</h2>
                                    <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Fechar"></button>
                                </div>
                                
                                <div class="modal-body">
                                    <p class="text-body-secondary mb-4">
                                        Você tem certeza que deseja excluir esta impressora? Esta ação não poderá ser desfeita.
                                    </p>
                                    
                                    <div class="d-flex justify-content-end gap-2">
                                        <button type="button" class="btn btn-outline-secondary px-4" data-bs-dismiss="modal">
                                            Não
                                        </button>
                                        <button type="button" class="btn btn-danger px-4" id="btn-confirmar-exclusao">
                                            Sim, quero excluir
                                        </button>
                                    </div>
                                </div>
                                
                            </div>
                        </div>
                    </div>
        `;
    }
}

customElements.define("hc-botao-options", BotaoOptions);