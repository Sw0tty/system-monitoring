export type Flow = {
    nodes: FlowNode[];
    edges: FlowEdge[];
}

export type FlowNode = {
    id: string;
    name: string;
    position: {
        x: number,
        y: number,
    };
    type: 'start' | 'linear' | 'condition';
    data: {
        function?: string;
        [key: string]: any;
    };
}

export type FlowEdge = {
    id: string;
    source: string;
    target: string;
}
