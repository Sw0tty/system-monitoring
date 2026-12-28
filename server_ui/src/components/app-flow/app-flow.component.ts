import { Component, input, signal, OnDestroy, OnInit, effect, forwardRef, inject, Injector, afterNextRender, computed } from '@angular/core';
import {
    EFResizeHandleType, IRect,
    FFlowModule, FExternalItemService, FCreateConnectionEvent,
    FReassignConnectionEvent, FDragStartedEvent, FCreateNodeEvent
} from '@foblex/flow';
import { NzIconModule } from 'ng-zorro-antd/icon';
import { Flow, FlowEdge, FlowNode } from '../../types/flow.type';
import { ControlValueAccessor, NG_VALUE_ACCESSOR, FormsModule } from '@angular/forms';
import { TasksService } from '../../services/tasks.service';
import { NzSelectModule } from 'ng-zorro-antd/select';
import { NzInputModule } from 'ng-zorro-antd/input';
import { catchError, from, map, Observable, throwError } from 'rxjs';
import { NzButtonComponent } from 'ng-zorro-antd/button';
import { FlowNodeModalService } from './components/flow-node-modal/flow-node-modal.service';


export type CommandFieldSchema = {
    key: string;
    label: string;
    type: 'text' | 'number' | 'select' | 'textarea';
    placeholder?: string;
    options?: { label: string; value: any }[];
    defaultValue?: any;
};

export type CommandOption = {
    label: string;
    value: string;
    fields?: CommandFieldSchema[];
};


@Component({
    selector: 'app-flow',
    standalone: true,
    imports: [
        FFlowModule,
        NzIconModule,
        NzSelectModule,
        NzInputModule,
        FormsModule,
        NzButtonComponent,
    ],
    providers: [
    {
        provide: NG_VALUE_ACCESSOR,
        useExisting: forwardRef(() => AppFlowComponent),
        multi: true,
    },
    FExternalItemService],
    templateUrl: './app-flow.component.html',
    styleUrl: './app-flow.component.scss',
})
export class AppFlowComponent implements OnInit, OnDestroy, ControlValueAccessor {

    private readonly injector = inject(Injector);
    private readonly flowNodeModalService = inject(FlowNodeModalService);
    protected readonly eResizeHandleType = EFResizeHandleType;
    private bodyObserver?: MutationObserver;
    public readonly instanceId = crypto.randomUUID();
    private startNodeTemplate: FlowNode = { id: 'start-node', parent_id: undefined, type: 'start', name: 'START', position: { x: 0, y: 0 }, size: undefined, data: {} };
    private tasksService = inject(TasksService);
    public renderingReady = input<boolean>(true);

    public isDraggingItem = signal<boolean>(false);
    public isOverTrash = signal<boolean>(false);
    public isDisabled = signal(false);
    public draggedConnectionId: string | null = null;
    public draggedNodeIds: string[] = [];

    public nodes = signal<FlowNode[]>([this.startNodeTemplate]);
    public connections = signal<FlowEdge[]>([]);
    public taskFunctions = signal<{ label: string; value: any }[]>([]);
    private onChange: (value: Flow) => void = () => {};
    private onTouched: () => void = () => {};
    private isWritingFromForm = false;
    public nodesWithConstants = computed(() => this.getNodesWithConstants());

    constructor() {
        effect(() => {
            const currentNodes = this.nodes();
            const currentEdges = this.connections();

            if (this.isWritingFromForm) {
                return;
            }

            this.onChange({ nodes: currentNodes, edges: currentEdges });
            this.onTouched();
        });
    }

    async ngOnInit(): Promise<void> {
        const commands = (await this.tasksService.getCommands()).data;
        this.taskFunctions.set(commands);

        this.bodyObserver = new MutationObserver((mutations) => {
            const modals = document.querySelectorAll('nz-modal-container, .ant-modal-content');
            const targetModal = modals[modals.length - 1] as HTMLElement | undefined;
            if (!targetModal) return;

            for (const mutation of mutations) {
                mutation.addedNodes.forEach((node) => {
                    if (
                        node instanceof HTMLElement &&
                        !targetModal.contains(node) &&
                        (node.classList.contains('f-external-item') ||
                        node.classList.contains('f-external-item-preview') ||
                        node.hasAttribute('fexternalitem') ||
                        node.querySelector('[fexternalitem]'))
                    ) {
                        setTimeout(() => {
                            targetModal.appendChild(node);
                            node.style.setProperty('z-index', '2000', 'important');
                        }, 0);
                    }
                });
            }
        });

        this.bodyObserver.observe(document.body, { childList: true, subtree: true });
    }

    ngOnDestroy(): void {
        this.bodyObserver?.disconnect();
    }

    public onDropToGroup(event: any): void {
        const targetGroupId = event.targetGroupId;
        const movedNodes = event.nodeIds;
        const targetNode = this.nodes().find(node => node.id === targetGroupId);
        if (!targetNode || targetNode.type !== 'container') {
            return
        }
        this.nodes.update((list) =>
            list.map((node) => {
                return (movedNodes.includes(node.id)) && node.id !== targetGroupId && node.type !== 'container' ? { ...node, parent_id: targetGroupId } : node;
            })
        );
    }

    public onGroupSizeChange(groupId: string, rect: IRect): void {
        this.nodes.update((list) =>
            list.map((node) =>
            node.id === groupId
                ? {
                    ...node,
                    position: { x: rect.x, y: rect.y },
                    size: { width: Math.round(rect.width), height: Math.round(rect.height) },
                }
                : node
            )
        );
    }

    public onMoveNodes(event: any): void {
        const movedList = event?.fNodes ?? [];
        if (!movedList.length) {
            return;
        }

        const posMap = new Map<string, { x: number, y: number }>();
        for (const item of movedList) {
            const id = item.fNodeId ?? item.id;
            const pos = item.fNodePosition ?? item.position;
            if (id && pos) {
                posMap.set(id, { x: pos.x, y: pos.y });
            }
        }

        this.nodes.update((list) =>
            list.map((node) => {
                const nextPos = posMap.get(node.id);
                return nextPos ? { ...node, position: nextPos } : node;
            })
        );
    }

    public writeValue(value: Flow | null): void {
        this.isWritingFromForm = true;

        const initialNodes = value?.nodes?.length ? value.nodes : [this.startNodeTemplate];
        const initialEdges = value?.edges ?? [];

        this.nodes.set(initialNodes);
        this.connections.set(initialEdges);

        if (!value?.nodes?.length) {
            queueMicrotask(() => this.onChange({ nodes: initialNodes, edges: initialEdges }));
        }

        queueMicrotask(() => {
            this.isWritingFromForm = false;
        });
    }

    public registerOnChange(fn: (value: Flow) => void): void {
        this.onChange = fn;
    }

    public registerOnTouched(fn: () => void): void {
        this.onTouched = fn;
    }

    public setDisabledState(isDisabled: boolean): void {
        this.isDisabled.set(isDisabled);
    }

    public onCreateConnection(event: FCreateConnectionEvent): void {
        if (!event.sourceId || !event.targetId) {
            return;
        }

        this.connections.update((list) => [
            ...list,
            {
                id: `conn-${Date.now()}`,
                source: event.sourceId,
                target: event.targetId!,
            },
        ]);
    }

    public onCreateNode(event: FCreateNodeEvent): void {
        const newNode: FlowNode = {
            id: `node-${Date.now()}`,
            parent_id: undefined,
            size: undefined,
            name: event.data?.name ?? 'Новый блок',
            type: event.data.type,
            position: {
                x: event.externalItemRect.x,
                y: event.externalItemRect.y,
            },
            data: {},
        };

        this.nodes.update((list) => [...list, newNode]);

        if (newNode.type !== 'container') {
            afterNextRender(
                () => {
                    this.onEditFlowNodeHandler(newNode, true);
                },
                { injector: this.injector }
            );
        }
    }

    public getNodesWithConstants(): Record<string, FlowNode[]> {
        const nodesWithConstants: Record<string, FlowNode[]> = {};

        for (const node of this.nodes()) {
            if (node.type === 'constants' || !node.data) continue;
            for (const [pKey, paramValue] of Object.entries(node.data)) {
                if (pKey === 'function') continue;
                if (paramValue?.type === 'constant' && paramValue.key) {
                    const constKey = paramValue.key;
                    if (!nodesWithConstants[constKey]) {
                        nodesWithConstants[constKey] = [];
                    }
                    if (!nodesWithConstants[constKey].includes(node)) {
                        nodesWithConstants[constKey].push(node);
                    }
                }
            }
        }
        return nodesWithConstants;
    }

    public onEditFlowNodeHandler(node: FlowNode, isNew?: boolean): void {
        const constNodesData = this.nodes().filter((n) => n.type === 'constants').flatMap((filteredNode) => Object.entries<{ label: string, value: string }>(filteredNode.data));
        const constants = [];
        for (let [key, value] of constNodesData) {
            constants.push({ label: value.label, value: key });
        }
        this.flowNodeModalService.openEditModal(node, { editNodeHandler: (n: any) => this.onEditFlowNodeHandler(n), usedConstsInNodes: this.nodesWithConstants, commands: { webCommands: this.taskFunctions() }, scenarioConstants: constants })
        .subscribe(formData => {
            if (isNew && !formData) {
                this.nodes.update((list) => list.filter((n) => node.id !== n.id));
                return;
            }
            if (!formData) { return; }

            this.nodes.update((list) =>
                list.map((node) => {
                    return node.id === formData.id ? formData : node;
                })
            );
        });
    }

    public onReassignConnection(event: FReassignConnectionEvent): void {
        // if (event.endpoint === 'target' && !event.nextTargetId) {
        //     this.connections.update((list) => list.filter(el => el.id !== event.connectionId));
        //     return;
        // }
        this.connections.update((list) =>
            list.map((conn) => {
                if (conn.id !== event.connectionId) {
                    return conn;
                }

                if (event.endpoint === 'source' && event.nextSourceId) {
                    return { ...conn, source: event.nextSourceId };
                }

                if (event.endpoint === 'target' && event.nextTargetId) {
                    return { ...conn, target: event.nextTargetId };
                }

                return conn;
            })
        );
    }

    public onDragStarted(event: FDragStartedEvent): void {
        document.body.classList.add('foblex-dragging');
        if (event.kind === 'drag-node' && ((event as any).data.fNodeIds ?? []).length === 1 && ((event as any).data.fNodeIds ?? [])[0] === 'start-node') {
            return;
        }

        this.isOverTrash.set(false);
        if (event.kind === 'reassign-connection') {
            this.isDraggingItem.set(true);
            this.draggedConnectionId = (event as any).data.fConnectionId ?? null;
        }

        if (event.kind === 'drag-node') {
            this.isDraggingItem.set(true);
            this.draggedNodeIds = (event as any).data.fNodeIds ?? [];
        }
    }

    public onNodePointerDown(event: PointerEvent, node: any): void {
        if (event.button !== 0 || !node.parent_id) {
            return;
        }

        const target = event.target as HTMLElement;
        if (target.closest('[fConnector], .port') || target.closest('.edit-node-handler')) {
            return;
        }

        const originalParentId = node.parent_id;
        const startX = event.clientX;
        const startY = event.clientY;
        let hasMoved = false;

        this.nodes.update((list) =>
            list.map((n) => (n.id === node.id ? { ...n, parent_id: undefined } : n))
        );

        const onPointerMove = (moveEvent: PointerEvent) => {
            const dx = Math.abs(moveEvent.clientX - startX);
            const dy = Math.abs(moveEvent.clientY - startY);
            if (dx > 3 || dy > 3) {
                hasMoved = true;
            }
        };

        const onPointerUp = () => {
            window.removeEventListener('pointermove', onPointerMove);
            window.removeEventListener('pointerup', onPointerUp);
            if (!hasMoved) {
                this.nodes.update((list) =>
                    list.map((n) => (n.id === node.id ? { ...n, parent_id: originalParentId } : n))
                );
            }
        };

        window.addEventListener('pointermove', onPointerMove);
        window.addEventListener('pointerup', onPointerUp);
    }

    public onDragEnded(): void {
        document.body.classList.remove('foblex-dragging');
        if (this.isOverTrash()) {
            if (this.draggedConnectionId) {
                const id = this.draggedConnectionId;
                this.connections.update((list) => list.filter(el => el.id !== id));
            }

            if (this.draggedNodeIds.length) {
                const ids = new Set(this.draggedNodeIds.filter(nodeId => nodeId !== 'start-node'));
                this.nodes.update((list) => list.filter((n) => !ids.has(n.id)));
                this.connections.update((list) =>
                    list.filter(
                        (c) => !ids.has(c.source.replace('out-', '')) && !ids.has(c.target.replace('in-', ''))
                    )
                );
            }
        }
        this.isDraggingItem.set(false);
        this.draggedConnectionId = null;
        this.draggedNodeIds = [];
    }

    public exportFlowToFile() {
        const jsonString = JSON.stringify({
            nodes: this.nodes(),
            edges: this.connections(),
        }, null, 4);
        const blob = new Blob([jsonString], { type: 'application/json' });
        const url = URL.createObjectURL(blob);

        const link = document.createElement('a');
        link.href = url;
        link.download = `flow-${Date.now()}.json`;
        link.click();

        URL.revokeObjectURL(url);
    }

    importFromJson<T = unknown>(file: File): Observable<T> {
        if (!file.name.endsWith('.json') && file.type !== 'application/json') {
            return throwError(() => new Error('Неверный формат файла. Ожидается .json'));
        }

        return from(file.text()).pipe(
            map((text) => JSON.parse(text) as T),
            catchError((err) =>
                throwError(() => new Error(`Ошибка парсинга JSON: ${(err as Error).message}`))
            )
        );
    }

    onFileSelected(event: Event): void {
        const input = event.target as HTMLInputElement;
        const file = input.files?.[0];
        if (!file) return;

        this.importFromJson<Flow>(file).subscribe({
            next: (data) => {
                this.nodes.set(data.nodes);
                this.connections.set(data.edges);
            },
            error: (err: Error) => {},
        });
        input.value = '';
    }

}
