"""Selección explícita de dispositivo; sin fallback silencioso ni inferencia inventada."""


def configure(device, torch_module=None, reserve_bytes=512*1024*1024, minimum_free_bytes=1536*1024*1024):
    if device == 'cpu':
        return {'device':'cpu','cuda':None}
    if device != 'cuda':
        raise ValueError('dispositivo no admitido')
    if torch_module is None:
        import torch as torch_module
    torch = torch_module
    version = torch.version.cuda
    if not version or int(version.split('.')[0]) >= 13:
        raise RuntimeError('se requiere PyTorch CUDA anterior a 13')
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA no disponible: revisar controlador y PyTorch')
    capability = tuple(torch.cuda.get_device_capability(0))
    if capability < (6, 1):
        raise RuntimeError('GPU anterior a Pascal SM 6.1')
    arches = set(torch.cuda.get_arch_list())
    if capability[0] == 6 and not arches.intersection({'sm_60','sm_61','compute_60','compute_61'}):
        raise RuntimeError('PyTorch no incluye código compatible con Pascal')
    free, total = torch.cuda.mem_get_info(0)
    if reserve_bytes < 0 or free < minimum_free_bytes or total <= reserve_bytes:
        raise RuntimeError('VRAM libre insuficiente o reserva inválida')
    fraction = min(0.80, (free-reserve_bytes)/total)
    if fraction <= 0:
        raise RuntimeError('VRAM libre insuficiente para la reserva')
    # El límite solo cubre el asignador de PyTorch, no otras reservas de CUDA.
    torch.cuda.set_per_process_memory_fraction(fraction, 0)
    return {'device':'cuda:0','cuda':version,'capability':list(capability),'vram_free_bytes':int(free),
            'vram_total_bytes':int(total),'reserve_bytes':int(reserve_bytes),'torch_allocator_fraction':fraction,
            'limitation':'el límite cubre el asignador de PyTorch, no todas las reservas CUDA'}
