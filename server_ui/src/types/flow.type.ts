export type Flow = {
    nodes: FlowNode[];
    edges: FlowEdge[];
}

export type FlowNode = {
    id: string;
    title: string;
    position: {
        x: number,
        y: number,
    };
    type: 'start' | 'linear' | 'condition';
}

export type FlowEdge = {
    id: string;
    source: string;
    target: string;
}
