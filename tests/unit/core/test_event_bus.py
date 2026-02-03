import pytest
from src.core.events.event_bus import EventBus
from src.core.domain.domain_event import DomainEvent


@pytest.mark.asyncio
async def test_event_bus_subscribe_and_publish():
    bus = EventBus()
    received_events = []
    
    async def handler(event: DomainEvent):
        received_events.append(event)
    
    bus.subscribe("test.event", handler)
    
    event = DomainEvent(event_type="test.event", aggregate_id="123")
    await bus.publish(event)
    
    assert len(received_events) == 1
    assert received_events[0].event_type == "test.event"


@pytest.mark.asyncio
async def test_event_bus_multiple_subscribers():
    bus = EventBus()
    count = [0]
    
    async def handler1(event: DomainEvent):
        count[0] += 1
    
    async def handler2(event: DomainEvent):
        count[0] += 10
    
    bus.subscribe("test.event", handler1)
    bus.subscribe("test.event", handler2)
    
    event = DomainEvent(event_type="test.event")
    await bus.publish(event)
    
    assert count[0] == 11


@pytest.mark.asyncio
async def test_event_bus_clear():
    bus = EventBus()
    
    async def handler(event: DomainEvent):
        pass
    
    bus.subscribe("test.event", handler)
    bus.clear()
    
    assert len(bus._subscribers) == 0
