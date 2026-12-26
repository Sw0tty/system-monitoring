export type Flow = {
    nodes: FlowNode[];
    edges: FlowEdge[];
}

export type FlowNode = {
    id: string;
    parent_id: string | undefined;
    name: string;
    position: {
        x: number,
        y: number,
    };
    size: {
        width: number,
        height: number,
    } | undefined;
    type: 'start' | 'linear' | 'condition' | 'container' | 'constants' | 'reference';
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
