import { Component, input, signal, OnDestroy, OnInit, effect, forwardRef } from '@angular/core';
import { FFlowModule, FExternalItemService, FCreateConnectionEvent, FReassignConnectionEvent, FDragStartedEvent, FCreateNodeEvent } from '@foblex/flow';
import { NzIconModule } from 'ng-zorro-antd/icon';
import { Flow, FlowEdge, FlowNode } from '../../types/flow.type';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';


@Component({
    selector: 'app-flow',
    standalone: true,
    imports: [FFlowModule, NzIconModule],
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

    private bodyObserver?: MutationObserver;
    public readonly instanceId = crypto.randomUUID();
    private startNodeTemplate: FlowNode = { id: 'start-node', type: 'start', name: 'START', position: { x: 0, y: 0 } };
    public renderingReady = input<boolean>(true);

    public isDraggingItem = signal<boolean>(false);
    public isOverTrash = signal<boolean>(false);
    public isDisabled = signal(false);
    public draggedConnectionId: string | null = null;
    public draggedNodeIds: string[] = [];

    public nodes = signal<FlowNode[]>([this.startNodeTemplate]);
    public connections = signal<FlowEdge[]>([]);
    // public nodes = signal<FlowNode[]>([
    //     { id: 'start-node', type: 'start', title: 'START', position: { x: 0, y: 0 } },
    //     { id: 'node-1', type: 'linear', title: 'Блок 1', position: { x: 100, y: 150 } },
    //     { id: 'node-2', type: 'linear', title: 'Блок 2', position: { x: 400, y: 100 } },
    //     { id: 'node-3', type: 'linear', title: 'Блок 3', position: { x: 400, y: 260 } },
    // ]);

    // public connections = signal<FlowEdge[]>([
    //     { id: 'conn-1', source: 'out-node-1', target: 'in-node-2' },
    // ]);

    private onChange: (value: Flow) => void = () => {};
    private onTouched: () => void = () => {};
    private isWritingFromForm = false;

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

    ngOnInit(): void {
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
            name: event.data?.title ?? 'Новый блок',
            type: event.data.type,
            position: {
                x: event.externalItemRect.x,
                y: event.externalItemRect.y,
            },
        };

        this.nodes.update((list) => [...list, newNode]);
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

}
