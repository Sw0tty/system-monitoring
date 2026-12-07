import { Component, input, signal } from '@angular/core';
import { FFlowModule, FCreateConnectionEvent, FReassignConnectionEvent, IPoint, EFMarkerType, FDragStartedEvent } from '@foblex/flow';


interface INode {
    id: string;
    title: string;
    position: IPoint;
}

interface IConnection {
    id: string;
    source: string;
    target: string;
}

@Component({
    selector: 'app-flow',
    standalone: true,
    imports: [FFlowModule],
    templateUrl: './app-flow.component.html',
    styleUrl: './app-flow.component.scss',
})
export class AppFlowComponent {

    public renderingReady = input<boolean>(true);
    protected readonly eMarkerType = EFMarkerType;

    public isDraggingItem = signal<boolean>(false);

    public nodes = signal<INode[]>([
        { id: 'node-1', title: 'Блок 1', position: { x: 100, y: 150 } },
        { id: 'node-2', title: 'Блок 2', position: { x: 400, y: 100 } },
        { id: 'node-3', title: 'Блок 3', position: { x: 400, y: 260 } },
    ]);

    public connections = signal<IConnection[]>([
        { id: 'conn-1', source: 'out-node-1', target: 'in-node-2' },
    ]);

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
        if (event.kind === 'reassign-connection') {
            this.isDraggingItem.set(true);
            // this.draggedConnectionId = event.data?.connectionId ?? (event as any).fConnectionId ?? null;
        }

        if (event.kind === 'drag-node') {
            this.isDraggingItem.set(true);
            // this.draggedNodeIds = event.data?.fNodeIds ?? (event as any).fNodeIds ?? [];
        }
    }

    public onDragEnded(): void {
        this.isDraggingItem.set(false);
        // this.draggedConnectionId = null;
        // this.draggedNodeIds = [];
    }
}
